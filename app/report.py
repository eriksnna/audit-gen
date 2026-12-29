import base64
import re
import unicodedata
from datetime import datetime
from html import escape
from string import Template

from app.rules import parse_point
from app.storage import ASSETS_DIR, TEMPLATES_DIR

STATUS_LABELS = {
    "success": "Sucesso total",
    "warning": "Alerta",
    "silent_failure": "Falha silenciosa detectada",
    "error": "Erro identificado",
}
STATUS_SUMMARY = {
    "success": "Todos os servidores constam como protegidos no painel e a simulação de restauro listou a estrutura de diretórios corretamente. Nenhuma ação corretiva foi necessária.",
    "warning": "Os backups estão sendo executados, mas foram identificados pontos de atenção que podem causar falhas futuras, detalhados abaixo.",
    "silent_failure": "O backup consta como concluído, mas há uma falha oculta, detalhada abaixo.",
    "error": "Foi identificado um backup com erro, detalhado abaixo.",
}
CHECK = '<svg viewBox="0 0 24 24"><path d="M5 12.5l4.2 4.2L19 7" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/></svg>'


def e(value):
    return escape(str(value or ""))


def slugify(text):
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    return re.sub(r"[^A-Za-z0-9]+", "_", text).strip("_")


def fmt_point(value):
    return parse_point(value).strftime("%d/%m/%Y %H:%M")


def fmt_date(value):
    return datetime.strptime(value, "%Y-%m-%d").strftime("%d/%m/%Y")


def pill(ok, text_ok, text_bad):
    if ok:
        return f'<span class="ok"><i>{CHECK}</i>{text_ok}</span>'
    return f'<span class="ok bad"><i>!</i>{text_bad}</span>'


def logo_html():
    path = ASSETS_DIR / "logo.svg"
    if not path.exists():
        return "<span></span>"
    data = base64.b64encode(path.read_bytes()).decode()
    return f'<img src="data:image/svg+xml;base64,{data}">'


def owners_text(group):
    return ", ".join(group["owners"])


def servers_table(servers):
    rows, notes = [], []
    for entry in servers:
        s = entry["item"]
        mark = ""
        if s.get("note"):
            notes.append(s["note"])
            mark = f"<sup> {'*' * len(notes)}</sup>"
        rows.append(
            f'<tr><td class="srv">{e(s["name"])}{mark}</td>'
            f'<td>{pill(s["protected"], "Protegido", "Não protegido")}</td>'
            f'<td>{fmt_point(s["last_point"])}</td>'
            f'<td>{pill(s["restore_listed_dirs"], "Listou diretórios", "Falhou")}</td>'
            f'<td class="num">{e(s["incremental_size"])}</td>'
            f'<td class="num">{e(s["total_size"])}</td></tr>'
        )
    head = ("<tr><th>Servidor</th><th>Status</th><th>Último ponto</th><th>Restauro</th>"
            '<th class="num">Incremental</th><th class="num">Total em nuvem</th></tr>')
    footnotes = "".join(f'<p class="note"><b>{"*" * (i + 1)}</b> {e(t)}</p>' for i, t in enumerate(notes))
    return f"<h3>Servidores auditados</h3><table>{head}{''.join(rows)}</table>{footnotes}"


def sql_section(instances):
    if not instances:
        return ""
    cards = []
    for entry in instances:
        s = entry["item"]
        dbs = ", ".join(s.get("databases", [])) or "—"
        extra = ""
        for exc in s.get("exceptions", []):
            if exc.get("note"):
                extra += f'<small>{e(exc["database"])}: {e(exc["note"])}</small>'
        if s.get("note"):
            extra += f'<small>{e(s["note"])}</small>'
        cards.append(
            f'<div><h4>{e(s["name"])}</h4>'
            f'{pill(s["protected"], "Protegida", "Não protegida")}'
            f'<small>Último ponto</small><b>{fmt_point(s["last_point"])}</b>'
            f'<small>Bancos ({len(s.get("databases", []))})</small><span class="dbs">{e(dbs)}</span>{extra}</div>'
        )
    return f'<h3>Banco de dados (SQL Server)</h3><div class="sql">{"".join(cards)}</div>'


def alert_blocks(groups, css_class=""):
    return "".join(
        f'<div class="alert {css_class}"><span class="ai">!</span><div><b>{e(owners_text(g))}</b>'
        f'<p>{e(g["alert"]["client_text"])}</p></div></div>'
        for g in groups
    )


def closing(status, observations):
    rows = ""
    for key, label in STATUS_LABELS.items():
        if key == status:
            rows += f'<div class="cl"><span class="cb on">{CHECK}</span><b>{label}</b></div>'
        else:
            rows += f'<div class="cl off"><span class="cb"></span>{label}</div>'
    text = observations or "Nenhuma ação corretiva foi necessária."
    return (f'<h3>Encerramento</h3><div class="close"><div class="box"><small>Status final</small>{rows}</div>'
            f'<div class="box"><small>Observações e ações de correção</small><p>{e(text)}</p></div></div>')


def build_html(week, result):
    status = result["status"]
    servers, instances = result["servers"], result["sql"]
    total = len(servers)
    protected = sum(1 for s in servers if s["item"]["protected"])
    restored = sum(1 for s in servers if s["item"]["restore_listed_dirs"])
    alert_count = len(result["alerts"]) + len(result["licensing"])
    icon = CHECK if status == "success" else "!"
    plural = "servidor auditado" if total == 1 else "servidores auditados"

    body = f"""<header>{logo_html()}<div class="tag">Auditoria Semanal de Backup<br>Acronis Cyber Protect Cloud</div></header>
<div class="eyebrow">Auditoria Semanal de Backup</div><h1>{e(week["client"])}</h1>
<div class="sub">Auditoria realizada em {fmt_date(week["date"])} · {total} {plural} · Acronis Cyber Protect Cloud</div>
<div class="result"><div><div class="lbl">Resultado da auditoria</div>
<h2><span class="dot {status}">{icon}</span>{STATUS_LABELS[status]}</h2><p>{STATUS_SUMMARY[status]}</p></div>
<div class="stats"><div><b>{protected}/{total}</b><small>servidores protegidos</small></div>
<div><b>{restored}/{total}</b><small>restauros simulados</small></div>
<div><b>{alert_count}</b><small>{"ponto de atenção" if alert_count == 1 else "pontos de atenção"}</small></div></div></div>
{servers_table(servers)}
{sql_section(instances)}
{"<h3>Pontos de atenção</h3>" + alert_blocks(result["alerts"]) if result["alerts"] else ""}
{"<h3>Licenciamento</h3>" + alert_blocks(result["licensing"], "licensing") if result["licensing"] else ""}
{closing(status, week.get("observations"))}"""

    template = Template((TEMPLATES_DIR / "report.html").read_text(encoding="utf-8"))
    css = (TEMPLATES_DIR / "report.css").read_text(encoding="utf-8")
    title = f'Auditoria Semanal - {week["client"]} - {fmt_date(week["date"])}'
    return template.safe_substitute(title=e(title), css=css, body=body)


def build_message(week, result):
    status = result["status"]
    lines = [
        "Prezados,",
        "",
        f'Segue em anexo o relatório da Auditoria Semanal de Backup de {week["client"]}, realizada em {fmt_date(week["date"])}.',
        "",
        f"**Resultado:** {STATUS_LABELS[status].lower()}. {STATUS_SUMMARY[status]}",
    ]
    for title, groups in (("Pontos de atenção", result["alerts"]), ("Licenciamento", result["licensing"])):
        if groups:
            lines += ["", f"**{title}**"]
            lines += [f'- {g["alert"]["client_text"]} ({owners_text(g)})' for g in groups]
    lines += ["", "Ficamos à disposição.", "", "Atenciosamente,", ""]
    return "\n".join(lines)


def file_stem(week):
    return f'Auditoria_Semanal_{slugify(week["client"])}_{week["date"]}'
