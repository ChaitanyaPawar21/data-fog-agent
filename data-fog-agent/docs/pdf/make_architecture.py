"""Builds the architecture write-up: how Data Fog Agent is built and how it works.

    pip install reportlab
    python docs/pdf/make_architecture.py ../architecture/data-fog-agent-architecture.pdf

Every number in it comes from metrics/PERF_LOG.md or PROGRESS.md. Update them there first.
"""

import math
import sys
from pathlib import Path

from reportlab.graphics.shapes import Drawing, Line, PolyLine, Polygon, Rect, String
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    KeepTogether,
    PageBreak,
    Paragraph,
    Preformatted,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

OUT = Path(sys.argv[1])

INK = colors.HexColor("#18181b")
MUTED = colors.HexColor("#71717a")
LINE = colors.HexColor("#a1a1aa")
BLUE = colors.HexColor("#dbeafe")
GREEN = colors.HexColor("#dcfce7")
AMBER = colors.HexColor("#fef3c7")
VIOLET = colors.HexColor("#ede9fe")
GREY = colors.HexColor("#f4f4f5")
RED = colors.HexColor("#fee2e2")

styles = getSampleStyleSheet()
H1 = ParagraphStyle("h1", parent=styles["Heading1"], fontSize=17, spaceBefore=4, spaceAfter=8, keepWithNext=1)
H2 = ParagraphStyle("h2", parent=styles["Heading2"], fontSize=12.5, spaceBefore=10, spaceAfter=4, keepWithNext=1)
BODY = ParagraphStyle("body", parent=styles["BodyText"], fontSize=10, leading=14.5)
SMALL = ParagraphStyle("small", parent=BODY, fontSize=9, leading=12.5)
BULLET = ParagraphStyle("bullet", parent=BODY, leftIndent=12, bulletIndent=2)
CAPTION = ParagraphStyle("cap", parent=BODY, fontSize=8.5, textColor=MUTED, alignment=1)
STEP = ParagraphStyle("step", parent=BODY, leftIndent=16, bulletIndent=2, spaceBefore=3)
SUB_BULLET = ParagraphStyle("sub", parent=BODY, leftIndent=28, bulletIndent=18)
CODE = ParagraphStyle(
    "code", parent=BODY, fontName="Courier", fontSize=8, leading=10.5, leftIndent=16,
    backColor=GREY, borderPadding=5, spaceBefore=4, spaceAfter=8,
)
CALLOUT = ParagraphStyle(
    "callout", parent=BODY, backColor=colors.HexColor("#f0f9ff"), borderPadding=8,
    borderColor=colors.HexColor("#7dd3fc"), borderWidth=0.6, spaceBefore=6, spaceAfter=12,
)

story = []


def h1(text):
    story.append(Paragraph(text, H1))


def h2(text):
    story.append(Paragraph(text, H2))


def p(text, style=BODY):
    story.append(Paragraph(text, style))


def bullets(*items, style=BULLET):
    for item in items:
        story.append(Paragraph(item, style, bulletText="•"))


def callout(text):
    story.append(Paragraph(text, CALLOUT))


def step(number, text):
    story.append(Paragraph(text, STEP, bulletText=f"{number}."))


def code(text):
    story.append(Preformatted(text.strip("\n"), CODE))


def table(rows, widths, style=BODY):
    data = [[Paragraph(str(cell), style) for cell in row] for row in rows]
    t = Table(data, colWidths=widths, repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), GREY),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#d4d4d8")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]))
    story.append(t)
    story.append(Spacer(1, 8))


def figure(drawing, caption, heading=None):
    parts = [Paragraph(heading, H1)] if heading else []
    parts += [drawing, Spacer(1, 4), Paragraph(caption, CAPTION), Spacer(1, 10)]
    story.append(KeepTogether(parts))


MONO = "<font face='Courier'>{}</font>".format

# ------------------------------------------------------------------ drawing helpers


def box(d, x, y, w, h, title, lines=(), fill=GREY, dashed=False):
    d.add(Rect(x, y, w, h, rx=5, ry=5, fillColor=fill, strokeColor=LINE, strokeWidth=0.8,
               strokeDashArray=[3, 2] if dashed else None))
    total = 12 + 10 * len(lines)
    top = y + h / 2 + total / 2 - 9
    d.add(String(x + w / 2, top, title, fontName="Helvetica-Bold", fontSize=9, fillColor=INK, textAnchor="middle"))
    for i, line in enumerate(lines):
        d.add(String(x + w / 2, top - 11 - 10 * i, line, fontName="Helvetica", fontSize=7.5,
                     fillColor=MUTED, textAnchor="middle"))


def arrowhead(d, x1, y1, x2, y2):
    angle = math.atan2(y2 - y1, x2 - x1)
    size = 5
    left = (x2 - size * math.cos(angle - 0.4), y2 - size * math.sin(angle - 0.4))
    right = (x2 - size * math.cos(angle + 0.4), y2 - size * math.sin(angle + 0.4))
    d.add(Polygon([x2, y2, *left, *right], fillColor=INK, strokeColor=INK, strokeWidth=0.5))


def arrow(d, points, label=None, label_at=None):
    flat = [v for point in points for v in point]
    d.add(PolyLine(flat, strokeColor=INK, strokeWidth=0.9))
    arrowhead(d, *points[-2], *points[-1])
    if label:
        lx, ly = label_at
        d.add(String(lx, ly, label, fontName="Helvetica-Oblique", fontSize=7, fillColor=MUTED, textAnchor="middle"))


def text(d, x, y, value, size=8, bold=False, color=INK, anchor="start"):
    d.add(String(x, y, value, fontName="Helvetica-Bold" if bold else "Helvetica", fontSize=size,
                 fillColor=color, textAnchor=anchor))


# ------------------------------------------------------------------ diagrams


def system_diagram():
    d = Drawing(482, 385)
    d.add(Rect(115, 52, 375, 330, fillColor=None, strokeColor=colors.HexColor("#d4d4d8"),
               strokeDashArray=[4, 3], strokeWidth=0.7))
    text(d, 120, 372, "Docker Compose (our system)", 7.5, True, MUTED)

    box(d, 0, 300, 95, 50, "Browser", ["chat, catalogue, alerts,", "approvals, settings"])
    box(d, 0, 226, 95, 48, "MCP client", ["Claude Desktop / Code", "personal API token"])
    box(d, 125, 300, 105, 50, "Next.js frontend", ["React + shadcn/ui", "proxies /api and /mcp"], fill=BLUE)
    box(d, 255, 245, 125, 115, "FastAPI backend", ["auth (JWT + cookie, tokens)", "catalogue + sources API",
                                                    "proposals + alerts API", "chat API (SSE stream)",
                                                    "MCP server (/mcp)", "agent tools + sql_guard"], fill=BLUE)
    box(d, 400, 300, 82, 50, "NVIDIA LLM", ["chat, tool calls,", "doc drafts"], fill=VIOLET, dashed=True)
    box(d, 400, 95, 82, 50, "Gemini", ["embeddings", "1536 dims"], fill=VIOLET, dashed=True)
    box(d, 255, 140, 125, 65, "App Postgres 16", ["pgvector + row-level", "security per org", "catalogue, proposals, audit"],
        fill=GREEN)
    box(d, 125, 160, 105, 40, "Redis", ["job queue + rate limits"], fill=AMBER)
    box(d, 125, 62, 105, 68, "arq worker", ["sync, PII scan, auto-docs,", "trust score, merges,",
                                            "embeddings, cron"], fill=AMBER)

    box(d, 0, 0, 110, 42, "Drive folder", ["csv / xlsx / pdf"])
    box(d, 122, 0, 110, 42, "Slack export", ["channels/*.json"])
    box(d, 255, 0, 125, 42, "Company Postgres DBs", ["sales / finance / support"])

    arrow(d, [(95, 325), (125, 325)], "HTTPS", (110, 331))
    arrow(d, [(230, 325), (255, 325)], "/api", (243, 329))
    arrow(d, [(95, 250), (255, 262)], "/mcp", (175, 261))
    arrow(d, [(380, 325), (400, 325)])
    text(d, 441, 290, "masked text only", 6.5, color=MUTED, anchor="middle")
    arrow(d, [(375, 245), (430, 145)], "query vector", (420, 200))
    arrow(d, [(318, 245), (318, 205)], "SQLAlchemy", (345, 222))
    arrow(d, [(262, 245), (215, 200)], "enqueue", (224, 228))
    arrow(d, [(178, 160), (178, 130)], "jobs", (192, 143))
    arrow(d, [(230, 110), (255, 150)], "upsert", (232, 135))
    arrow(d, [(230, 85), (400, 115)], "masked text", (330, 92))
    arrow(d, [(150, 62), (55, 42)])
    arrow(d, [(178, 62), (178, 42)])
    arrow(d, [(215, 62), (290, 42)], "connectors", (264, 56))
    arrow(d, [(380, 255), (392, 255), (392, 21), (380, 21)])
    text(d, 396, 82, "run_sql:", 6.5, color=MUTED)
    text(d, 396, 74, "read-only user", 6.5, color=MUTED)
    return d


def sync_diagram():
    d = Drawing(482, 205)
    steps = [
        ("Sync now", ["admin, or", "6-hourly cron"], GREY),
        ("Enqueue", ["sync-source-N", "one at a time"], AMBER),
        ("Connector", ["list_assets()", "with cursor"], AMBER),
        ("Upsert", ["assets, columns,", "permissions"], GREEN),
        ("Archive", ["missing assets", "never deleted"], GREEN),
        ("Embed", ["changed, masked", "-> Gemini"], VIOLET),
    ]
    width, gap = 72, 10
    for i, (title, lines, fill) in enumerate(steps):
        x = i * (width + gap)
        box(d, x, 148, width, 55, f"{i + 1}. {title}", lines, fill=fill)
        if i:
            arrow(d, [(x - gap, 175), (x, 175)])
    text(d, 0, 128, "Then, as separate worker jobs:", 8, True)
    follow_ups = [
        ("PII scan", ["changed assets:", "tag columns, raise alert"], RED),
        ("Auto-Docs", ["draft for every asset", "with no description"], VIOLET),
        ("Trust score", ["rescore everything,", "stale alerts"], GREEN),
        ("Merge detection", ["copies of files ->", "pending proposal"], AMBER),
    ]
    width, gap = 108, 16
    for i, (title, lines, fill) in enumerate(follow_ups):
        x = i * (width + gap)
        box(d, x, 62, width, 55, title, lines, fill=fill)
    text(d, 0, 40, "Each connector returns (changed assets, cursor of every asset that exists now).", 8)
    text(d, 0, 27, "Unchanged source = 0 assets processed. Every run writes a sync_runs row with status and error.", 8)
    text(d, 0, 14, "A docs job runs the PII scan first, so a draft never samples a column before it is tagged.", 8)
    return d


def agent_diagram():
    d = Drawing(482, 238)
    box(d, 0, 157, 88, 50, "1. Question", ["from the chat page"])
    box(d, 108, 157, 88, 50, "2. Mask PII", ["phone, Aadhaar,", "PAN, email -> XXXX"], fill=RED)
    box(d, 216, 147, 100, 70, "3. LLM step", ["system prompt + history", "+ 6 tool definitions", "max 8 steps"], fill=VIOLET)
    box(d, 362, 157, 120, 50, "6. Answer streamed", ["SSE: text, tool status,", "sources, result table"], fill=BLUE)
    box(d, 175, 27, 190, 82, "4. Run tool (backend code)", ["permission check: visible_asset_ids",
                                                             "run_sql -> sql_guard -> read-only DB",
                                                             "mask PII in results", "write audit_log"], fill=GREEN)
    box(d, 0, 37, 150, 62, "Tools", ["search_catalog   get_schema", "run_sql   search_knowledge",
                                       "find_owner   list_pii_columns"])
    box(d, 392, 43, 90, 50, "MCP client", ["calls step 4 directly", "(+ propose_merge)"])
    arrow(d, [(88, 182), (108, 182)])
    arrow(d, [(196, 182), (216, 182)])
    arrow(d, [(316, 182), (362, 182)], "no tool call", (339, 187))
    arrow(d, [(250, 147), (250, 109)], "tool call", (228, 127))
    arrow(d, [(300, 109), (300, 147)], "5. JSON result", (330, 127))
    arrow(d, [(392, 68), (365, 68)])
    d.add(Line(150, 68, 175, 68, strokeColor=LINE, strokeDashArray=[2, 2]))
    text(d, 266, 224, "loop until the model answers in text", 7, color=MUTED, anchor="middle")
    text(d, 0, 8, "Chat and MCP share step 4, so permissions, SQL safety, masking and auditing are written once.", 8)
    return d


def proposal_diagram():
    d = Drawing(482, 150)
    steps = [
        ("Proposed", ["by a worker job or", "an MCP client"], VIOLET),
        ("Pending", ["preview stored,", "nothing changed"], AMBER),
        ("Approved", ["by an admin or", "the owner"], GREEN),
        ("Executed", ["doc: text copied in", "merge: worker job"], GREEN),
        ("Done", ["every step in", "the audit log"], BLUE),
    ]
    width, gap = 84, 15
    for i, (title, lines, fill) in enumerate(steps):
        x = i * (width + gap)
        box(d, x, 90, width, 55, title, lines, fill=fill)
        if i:
            arrow(d, [(x - gap, 117), (x, 117)])
    box(d, 99, 15, 84, 45, "Rejected", ["draft dropped,", "not retried"], fill=RED)
    box(d, 297, 15, 84, 45, "Failed", ["e.g. a file changed", "since the proposal"], fill=RED)
    box(d, 396, 15, 84, 45, "Undone", ["originals back,", "merged file archived"])
    arrow(d, [(141, 90), (141, 60)], "reject", (156, 73))
    arrow(d, [(339, 90), (339, 60)])
    arrow(d, [(438, 90), (438, 60)], "undo (merge)", (414, 73))
    return d


def security_diagram():
    d = Drawing(482, 230)
    layers = [
        ("1. Tenant isolation", "Postgres row-level security on org_id, FORCED, app role is not a superuser", GREEN),
        ("2. Who may see what", "visible_asset_ids(user): one function shared by the UI, the agent and MCP", GREEN),
        ("3. SQL parse check", "sqlglot: one SELECT, no writes / SELECT INTO / locks, unknown functions refused", AMBER),
        ("4. Table check", "every table in the query must be one the user can see (CTEs handled)", AMBER),
        ("5. Database limits", "read-only DB user + READ ONLY transaction + 10 s timeout + LIMIT 200", BLUE),
        ("6. PII masking", "tagged columns masked (also through aliases) + regex net on free text", RED),
        ("7. Audit log", "every tool call, query, rejected query, MCP call, approval and merge step", GREY),
    ]
    for i, (title, detail, fill) in enumerate(layers):
        y = 230 - (i + 1) * 32
        inset = i * 6
        d.add(Rect(inset, y, 482 - 2 * inset, 27, rx=4, ry=4, fillColor=fill, strokeColor=LINE, strokeWidth=0.6))
        text(d, inset + 8, y + 10, title, 8.5, True)
        text(d, inset + 120, y + 10, detail, 7.5, color=colors.HexColor("#3f3f46"))
    return d


def auth_diagram():
    d = Drawing(482, 135)
    box(d, 0, 50, 120, 60, "Browser", ["access token in memory", "(15 min)", "refresh cookie: httpOnly"])
    box(d, 180, 50, 110, 60, "Next.js /api proxy", ["same origin", "no CORS needed"], fill=BLUE)
    box(d, 350, 50, 132, 60, "FastAPI auth", ["argon2 passwords", "JWT access token", "refresh token (7 days)"], fill=BLUE)
    arrow(d, [(120, 90), (180, 90)], "Bearer token", (150, 94))
    arrow(d, [(290, 90), (350, 90)])
    arrow(d, [(350, 65), (290, 65)])
    arrow(d, [(180, 65), (120, 65)], "Set-Cookie", (150, 56))
    text(d, 0, 27, "On a 401 the page calls /api/auth/refresh once with the cookie, gets a new access token and retries.", 8)
    text(d, 0, 12, "MCP clients don't log in. They send a personal API token (dfa_...); only its SHA-256 is stored.", 8)
    return d


# ------------------------------------------------------------------ content

story.append(Spacer(1, 35 * mm))
story.append(Paragraph("Data Fog Agent", ParagraphStyle("t", parent=H1, fontSize=30, leading=36)))
story.append(Paragraph("Architecture and how it works", ParagraphStyle("st", parent=H1, fontSize=17, textColor=MUTED)))
story.append(Spacer(1, 8 * mm))
callout("<b>The 30-second pitch.</b> Companies have data spread across databases, shared drives and Slack. "
        "Nobody knows what exists, which copy is right, who owns it, or where personal data sits. "
        "Data Fog Agent connects to those sources, builds one catalogue of every table, file and channel, "
        "and lets people ask questions in plain English. An AI agent searches the catalogue, reads team notes, "
        "and runs <b>safe, read-only SQL</b> to get real numbers. Around that it finds and masks personal data, "
        "drafts missing documentation, scores how far each asset can be trusted, and proposes merging copies of "
        "files. The same tools are served to Claude and other clients over MCP. Every user only sees data their "
        "team may see, and personal data is masked before anything reaches the AI.")
p("<b>Core principle:</b> the agent proposes, humans approve. Nothing destructive happens without "
  "approval, and nothing is ever deleted, only archived.")
story.append(Spacer(1, 5 * mm))
p("<b>Contents</b>")
bullets("1. What it does", "2. System architecture", "3. Tech stack and why", "4. Data model",
        "5. How it works: syncing sources", "6. How it works: answering a question",
        "7. How it works: PII Guard, Auto-Docs, Trust Score, File Merger", "8. The MCP server",
        "9. Security: seven layers", "10. Authentication", "11. Key design decisions",
        "12. Testing, evals and measured numbers", "13. Step by step: run it, connect a database, use it from the terminal",
        "14. Deployment", "15. Known limits and scaling", "16. Interview questions and answers")
story.append(PageBreak())

h1("1. What it does")
table([
    ["Module", "What it does", "Built in"],
    ["Fog Eraser", "Connectors for Postgres, a file drive and a Slack export; one catalogue; a chat agent that "
                   "answers questions and runs safe SQL", "Phases 0-3"],
    ["PII Guard", "Finds Aadhaar, PAN, phone, email, names and addresses in sampled values; tags the columns; "
                  "masks the values everywhere; raises an alert", "Phase 4"],
    ["Auto-Docs", "An LLM drafts descriptions for undocumented assets and their columns; an admin or the owner approves", "Phase 5"],
    ["Trust Score + Alerts", "0-100 score per asset with its reasons; alerts for stale data, schema changes and new personal data", "Phase 6"],
    ["File Merger", "Finds copies of the same file, stores a merge preview, merges only after approval, and can undo", "Phase 7"],
    ["MCP Server", "The agent's tools for Claude Desktop, Claude Code and other MCP clients, with the user's own permissions", "Phase 8"],
    ["Production polish", "Langfuse tracing, rate limits, 51-question evals, CI, HTTPS deployment with Caddy", "Phase 9"],
], [34 * mm, 112 * mm, 24 * mm])
h2("The demo company")
p(f"A generator builds <b>Chaiwala Co.</b>, a fictional Indian tea brand with realistic mess planted on purpose: "
  f"an old {MONO('orders')} table next to the real {MONO('orders_v2')}, amounts in "
  f"rupees in one and paise in the other, cryptic columns ({MONO('col_1..col_7')}), phone and Aadhaar "
  "numbers hidden in free-text ticket notes, three versions of the same sales report, and Slack messages that "
  "hold the real business rules (\"use orders_v2 not orders\", \"amounts in orders_v2 are in paise\"). "
  f"It also writes {MONO('ground_truth.yaml')} with the correct answers, every personal-data column and every "
  "group of copied files, so the system can be <b>tested</b> against it, not just demoed.")

figure(system_diagram(), heading="2. System architecture",
       caption="Figure 1. Components and how data moves between them. Dashed boxes are external AI services; the "
               "bottom row is the company's own data, read only. In production Caddy sits in front, handles HTTPS "
               "and sends /api and /mcp straight to FastAPI.")
h2("The parts")
bullets(
    f"<b>Next.js frontend:</b> the pages. In development it also proxies {MONO('/api')} and {MONO('/mcp')} to the "
    "backend, so the browser only talks to one origin and the refresh cookie works without CORS.",
    "<b>FastAPI backend:</b> auth, the catalogue, sources, proposals and alerts APIs, the chat API (which runs the "
    "agent and streams the answer as server-sent events) and the MCP server.",
    "<b>arq worker + Redis:</b> all slow work runs here, never inside an API request: syncing, PII scans, drafting "
    "docs, trust scores, merge detection and merges, embeddings. Redis also holds the rate-limit counters.",
    "<b>App Postgres:</b> the catalogue, users, permissions, conversations, proposals, alerts, API tokens and the "
    "audit log. pgvector stores embeddings for search by meaning. Row-level security keeps each company's rows apart.",
    "<b>Company sources:</b> read through connectors. The databases are read with a SELECT-only user.",
    "<b>AI services:</b> an NVIDIA-hosted LLM for chat and for doc drafts (a smaller model), Gemini for embeddings. "
    "Both get only PII-masked text and never see credentials. With Langfuse keys set, every model call is traced.",
)

h1("3. Tech stack and why")
table([
    ["Layer", "Choice", "Why"],
    ["API", "Python 3.12, FastAPI, uv", "Typed request models, dependency injection for auth and DB sessions, async streaming"],
    ["Database", "Postgres 16 + pgvector", "One database for relational data, vectors and security policies; no separate vector DB to sync"],
    ["ORM", "SQLAlchemy 2.0 + Alembic", "Session events let the org id be set per transaction; versioned migrations"],
    ["Jobs", "arq + Redis", "Small, async, cron built in; job ids prevent duplicate syncs"],
    ["SQL safety", "sqlglot", "Parses SQL into a tree, so checks look at structure, not text patterns"],
    ["PII detection", "Regex rules + Presidio with spaCy", "Runs locally, so finding personal data never means sending it to an LLM"],
    ["LLM", "NVIDIA API via OpenAI SDK", "OpenAI-compatible, so one base URL works with NVIDIA, OpenAI, vLLM or Ollama"],
    ["Embeddings", "gemini-embedding-2", "Stable, 8k-token input, normalized at 1536 dims to fit the vector column"],
    ["MCP", "Official MCP Python SDK, Streamable HTTP", "Standard protocol, so any MCP client works; stateless mode fits several API workers"],
    ["Tracing", "Langfuse (optional)", "Drop-in OpenAI client: every model call traced with no change to the agent code"],
    ["Frontend", "Next.js + TypeScript + shadcn/ui", "Fast to build clean pages; same-origin proxy for auth cookies"],
    ["Infra", "Docker Compose, Caddy, GitHub Actions", "Whole stack starts with one command; automatic HTTPS; lint, tests and evals in CI"],
], [24 * mm, 48 * mm, 98 * mm], SMALL)

h1("4. Data model")
p(f"Every table except {MONO('orgs')} has an {MONO('org_id')} and a row-level security policy on it.")
table([
    ["Area", "Tables", "Notes"],
    ["People", "orgs, users, groups, user_groups", "Roles: admin or member. Groups are teams like sales and finance."],
    ["Access", "api_tokens", "Personal tokens for MCP. Only the SHA-256 of a token is stored, with when it was last used."],
    ["Sources", "sources, sync_runs", "Connection settings are Fernet-encrypted and never returned by the API."],
    ["Catalogue", "assets, columns, asset_permissions", "An asset is a table, file or channel. Permissions map assets to groups; no rows = admins only. "
                  "Columns carry the PII tags and descriptions. Archived flag instead of delete."],
    ["Knowledge", "knowledge_snippets", "Slack messages with embeddings, tied to their channel asset (so channel permissions apply)."],
    ["Chat", "conversations", "Model history (for the next question) and display turns (for the page), per user."],
    ["Governance", "proposals, alerts, audit_log", "Proposals are doc drafts and merges with their preview and status. Alerts are stale, "
                   "schema_change or pii_found. The audit log records who did what, and which assets were used."],
], [24 * mm, 50 * mm, 96 * mm], SMALL)

figure(sync_diagram(), heading="5. How it works: syncing sources",
       caption="Figure 2. A sync, from the button to searchable assets, and the jobs that follow it.")
bullets(
    "<b>Postgres connector:</b> tables and views from information_schema, row estimates from pg_class. A table "
    "counts as changed when its columns or Postgres's own insert/update/delete counters change.",
    "<b>Files connector:</b> csv/xlsx headers become columns. If size and modified time are unchanged the file "
    "isn't even opened; a touched file with the same hash isn't a change.",
    "<b>Slack connector:</b> each channel is an asset and its messages become knowledge snippets.",
    "<b>Permissions</b> come from the source settings: a database maps to groups, drive sub-folders map to "
    "groups, Slack channels map to groups.",
    "Columns are updated in place, so descriptions and PII tags written later survive a re-sync.",
)

figure(agent_diagram(), heading="6. How it works: answering a question",
       caption="Figure 3. The agent loop. The model decides which tools to call; the backend decides what it may see.")
h2("Worked example")
p("Priya (sales team) asks: <i>\"How many orders are in the current orders table?\"</i>")
table([
    ["Step", "What happens"],
    ["1", "The question is PII-masked and added to the conversation history."],
    ["2", "The model calls <b>search_knowledge</b>(\"orders\") and finds the #data note: \"use orders_v2 not orders\"."],
    ["3", "It calls <b>search_catalog</b>(\"orders\") and gets both tables with dates, owners and trust scores, filtered to what sales may see."],
    ["4", "It calls <b>get_schema</b>(orders_v2) to read the columns and the exact table name for SQL."],
    ["5", "It calls <b>run_sql</b>(sales_db, \"SELECT count(*) FROM orders_v2\"). sql_guard checks it, adds LIMIT 200, runs it as the read-only user, masks results, and writes the audit log."],
    ["6", "The model answers \"3,000 orders, from sales_db.public.orders_v2, the current table per the #data channel\". The page shows the text as it streams, the result table (with a bar chart when the result is a name and a number) and source chips."],
], [14 * mm, 156 * mm], SMALL)
h2("Why the model can't break the rules")
p("The model only chooses <i>which</i> tool to call. Every tool is ordinary backend code that checks permissions, "
  "validates arguments (open models have no strict schema mode, so a wrong type or unknown tool is sent back as "
  "an error), and masks output. Tool results are labelled as data, not instructions, in the system prompt. On the "
  "8th step no tools are offered, so the loop always ends with an answer. A new conversation is saved together "
  "with its first answer, so a failed answer leaves nothing half-written.")

h1("7. How it works: PII Guard, Auto-Docs, Trust Score, File Merger")
p("These four run in the worker after a sync (Figure 2). None of them changes the company's data by itself.")
h2("PII Guard")
bullets(
    "For each changed table or file the connector returns up to 200 random non-empty values per column. "
    "They are scanned in memory and never stored.",
    "<b>Regex rules</b> find Aadhaar (checked with the Verhoeff checksum), PAN, phone and email. "
    "<b>Presidio</b> with a small spaCy model finds names and places in text columns.",
    "A column is tagged when 20% of its samples match. Free-text columns (notes, messages) are tagged on a "
    "single match and use the regex rules only, because name detection finds \"names\" in any prose.",
    "Tags only grow, and the Postgres sample is seeded, so a re-scan gives the same verdict.",
    "The tag is what switches masking on: run_sql, the catalogue, doc drafts and embeddings all read it. "
    "New personal data raises one alert per asset, naming columns and kinds, never values.",
)
h2("Auto-Docs")
bullets(
    "For every asset with no description the worker asks a small, fast model for JSON: one description plus "
    "one line per column. It is given names, types, up to 5 sample values per column and related Slack notes.",
    "<b>Personal-data columns send no values at all</b>, only their kind. Slack notes are only used if every group "
    "that can see the asset can also read that channel, because the approved text is shown to all its viewers.",
    "The draft is saved as a pending proposal. Nothing reaches the catalogue until a person approves it.",
)
h2("Trust Score and alerts")
table([
    ["Points", "For"],
    ["up to 30", "Freshness: 30 if modified in the last 7 days, 20 within 30 days, 10 within 90 days"],
    ["20", "Has an owner"],
    ["20", "Has an approved description"],
    ["15", "Used by the agent or MCP in the last 30 days (read from the audit log)"],
    ["15", "Not an older copy: assets with at least 3 shared column names and 60% overlap are grouped, and only the newest keeps the points"],
], [22 * mm, 148 * mm], SMALL)
p("Scores are refreshed nightly and after every sync, and the asset page shows the breakdown. A <b>stale</b> "
  "alert is raised when an asset hasn't changed in 90 days but was used in the last 30, and closes by itself when "
  "the data changes. A <b>schema change</b> alert is raised when a sync finds columns added, removed or retyped.")
h2("File Merger")
bullets(
    "<b>Detection:</b> within one drive, spreadsheet and CSV files with exactly the same column names (ignoring "
    "case) that also have similar names or at least 30% shared rows. Copies of copies join one group.",
    "<b>Preview:</b> files are stacked oldest first and the newest file wins a conflict. The key is the first "
    "*_id column that is filled and unique in every file, otherwise whole rows. The proposal stores row counts, "
    "exact duplicates, every conflicting row with all its versions, and a content hash of each file.",
    "<b>Execute, only after approval:</b> the job refuses if any file's hash changed since the proposal. It "
    "writes the merged file next to the newest original (never overwriting), moves the originals to an _archive "
    "folder, re-syncs, and narrows the result's groups to those that could see every original.",
    "<b>Undo:</b> the originals go back to their paths (the same catalogue rows, so tags and descriptions "
    "survive) and the merged file moves to _archive. Nothing is ever deleted.",
)
story.append(Spacer(1, 8))
figure(proposal_diagram(), caption="Figure 4. The life of a proposal. Doc drafts and merges share one table, one API and one page.")

h1("8. The MCP server")
p(f"The backend serves an MCP server at {MONO('/mcp')} (Streamable HTTP), so Claude Desktop, Claude Code or any "
  "other MCP client can use the catalogue. Tools: search_catalog, get_schema, run_sql, search_knowledge, "
  "find_owner, list_pii_columns and propose_merge.")
bullets(
    "<b>No permission code of its own.</b> Each MCP tool is a few lines that call the same function the chat "
    "agent calls (step 4 in Figure 3), with the actor recorded as \"mcp\". Permissions, SQL safety, masking and "
    "auditing are therefore identical by construction.",
    "<b>Auth:</b> a personal API token made on the Settings page, shown once. A small ASGI wrapper in front of "
    "the MCP app answers 401 without a valid token and limits each user to 60 requests a minute. A login JWT "
    "is not accepted there.",
    "<b>Stateless:</b> the API runs as two worker processes, so an in-memory MCP session would be lost when the "
    "next request landed on the other one.",
    "<b>propose_merge</b> exists only over MCP. It checks the files are visible, tabular and have the same "
    "columns, then creates a pending proposal. Nothing is merged until someone approves it in the app.",
)

figure(security_diagram(), heading="9. Security: seven layers",
       caption="Figure 5. Defence in depth. A query must pass every layer; each one alone would stop a different mistake.")
callout("<b>Why so many layers?</b> Each one covers a failure in another. If the SQL parser misses a trick, the "
        "read-only user and READ ONLY transaction still stop writes. If a PII column isn't tagged yet, the regex "
        "net on free text still masks Aadhaar and phone numbers. If app code forgets an org filter, row-level "
        "security still hides other companies' rows.")
p("On top of these, anything that changes data (a description, a merge) is only ever a proposal until a person "
  "approves it, and requests are rate-limited in Redis: login 10 a minute per address, chat 30 a minute per user, "
  "MCP 60 a minute per user.")

figure(auth_diagram(), heading="10. Authentication",
       caption="Figure 6. Short-lived access token in memory, long-lived refresh token in an httpOnly cookie.")
bullets(
    "JavaScript can't read the refresh cookie, so an XSS bug can't steal a long-lived session.",
    "The access token lives only in memory and expires in 15 minutes.",
    "Login checks a dummy hash when the email is unknown, so response time doesn't reveal which emails exist.",
    f"The cookie is scoped to {MONO('/api/auth')}, so it isn't sent with every request.",
    "API tokens are 32 random bytes with a dfa_ prefix. Only the hash is stored, so a database leak doesn't "
    "leak usable tokens. Revoking one takes effect on the next request.",
)

h1("11. Key design decisions")
table([
    ["Decision", "Alternative", "Why this one"],
    ["App connects as a non-superuser role with FORCE row-level security",
     "Superuser + WHERE org_id in code", "Superusers silently skip RLS. One forgotten WHERE would leak another company's data."],
    ["Org id set with set_config(..., true) in an after_begin hook",
     "SET per request + RESET", "Transaction-local settings can't leak to the next request on a pooled connection, even after a crash."],
    ["Connectors return changed assets + a cursor of every asset",
     "Return only changes", "Only-changes can't tell deleted from unchanged. The cursor makes archiving possible while staying incremental."],
    ["Parse SQL with sqlglot and allowlist unknown functions",
     "Regex blocklist", "Regex misses comments, casing and nesting. Dangerous Postgres functions are exactly the ones sqlglot doesn't know."],
    ["Mask by column name, following aliases, until nothing new",
     "Full column lineage", "Simple and errs toward masking more. Lineage can come later if it hides useful columns."],
    ["Find PII with local rules and Presidio", "Ask the LLM", "Detection must not itself send personal data out. It is also cheap, repeatable and testable against ground truth."],
    ["MCP tools call the agent's tool functions", "A separate MCP implementation", "One place for permissions and masking. A second copy would drift."],
    ["Stateless MCP over HTTP", "Sessions in memory", "Works with several API processes and behind a proxy without sticky routing."],
    ["Merge refuses if a file's hash changed since the preview", "Merge whatever is there now", "A person approved a specific preview. If the inputs changed, that approval no longer covers the result."],
    ["Plain tool loop", "LangGraph", "Eight steps of tool calls don't need a graph framework."],
    ["OpenAI-compatible API for the LLM", "Provider switch with two loops",
     "One loop, one history format; NVIDIA, OpenAI, vLLM and Ollama all speak it."],
    ["Archive, never delete", "Delete stale assets and merged originals", "Reversible, auditable, and matches the human-approves principle."],
    ["Slow work only in the worker", "Background tasks in the API", "A sync of a big source can't time out a request or slow down chat."],
], [52 * mm, 38 * mm, 80 * mm], SMALL)

h1("12. Testing, evals and measured numbers")
bullets(
    "<b>97 automated tests</b> run against a real Postgres and Redis (not mocks): row-level security between "
    "orgs, auth, catalogue permissions, sync and re-sync, every SQL safety rule, PII detection and masking, doc "
    "drafts, trust scores and alerts, merge and undo (files compared byte for byte), and MCP over JSON-RPC.",
    "The agent is tested with a <b>scripted fake model</b> that plays back tool calls. One test inspects every "
    "request the model would receive and asserts that no phone number, Aadhaar number, real name or address is in it.",
    "<b>Evals</b> run three checks against the demo ground truth: every personal-data column is tagged, every "
    "group of copied files is proposed for merging, and 51 questions get the right answer from the real model "
    "(finding assets, numbers, business rules, personal data, permissions, refusing to write). "
    "The run fails below 90% on questions or below 100% PII recall.",
    "<b>CI</b> (GitHub Actions) has three jobs: backend (ruff + pytest), frontend (types, lint, build) and evals.",
    "<b>A real browser run</b> with screenshots caught a bug no automated check could: a CSS variable that "
    "pointed at itself, which put the whole app in Times New Roman.",
)
h2("Measured numbers")
p(f"From {MONO('metrics/PERF_LOG.md')}, where each entry records how it was measured.")
table([
    ["What", "Result"],
    ["Agent evals", "51 of 51 questions correct (one run on the dev stack, real model)"],
    ["PII detection", "26 of 26 ground-truth columns tagged, no other column tagged"],
    ["Merge detection", "2 of 2 groups of copies found, with the expected row counts"],
    ["Backend tests", "97 pass against a real Postgres"],
    ["Full PII scan", "48.5 s -> 8.6 s (5.6x) by batching Presidio; 24 assets, 107 columns"],
    ["Auto-Docs draft", "19.5 s -> 1.7 s median on a small model. A later 24-asset comparison found the small model "
                        "less accurate, which is one reason every draft is approved by a person."],
    ["Read API latency", "Catalogue list: 21 ms median, 25 ms p95"],
    ["MCP latency", "tools/list: 19 ms median, 21 ms p95. run_sql (count on 3,000 rows): 55 ms median, 58 ms p95"],
    ["Backend image", "1.72 GB -> 1.01 GB by keeping the package cache out of the image"],
], [36 * mm, 134 * mm], SMALL)
callout("<b>Read these honestly.</b> Everything was measured on the seeded demo company on one laptop: 24 assets, "
        "tables of a few thousand rows. The latencies show per-request overhead, not behaviour at scale, and the "
        "eval score is a single run, not a stability measure.")

h1("13. Step by step: run it, connect a database, use it from the terminal")
p("A short user manual. The full guide with screenshots of every page is docs/how-to-use.pdf.")

h2("A. Run it on your machine")
step(1, f"Install Docker. In {MONO('data-fog-agent/')}, copy {MONO('.env.example')} to {MONO('.env')} and fill in "
        f"{MONO('JWT_SECRET')} and {MONO('CONFIG_ENCRYPTION_KEY')} (the commands that make them are in the file). "
        f"Add {MONO('LLM_API_KEY')} for chat and, optionally, {MONO('EMBEDDING_API_KEY')} for search by meaning.")
step(2, "Start the stack. The backend runs its migrations by itself on start-up.")
code("docker compose up --build")
step(3, "Create the first admin. It asks for a password.")
code("""
docker compose exec backend uv run python -m app.create_admin \\
    --org "Your Company" --email you@company.com --name "Your Name"
""")
step(4, "Open http://localhost:3000 and log in. To try the demo company instead, run "
        f"{MONO('docker compose exec backend uv run python /demo/generate.py')} and press <b>Sync now</b> on each source.")

h2("B. Connect your own Postgres database")
step(1, "In <b>your</b> database, create a login that can only read. The app also opens every connection "
        "read-only and only runs SELECT, but this role is the main guarantee.")
code("""
CREATE ROLE datafog_reader LOGIN PASSWORD 'pick-a-strong-one';
GRANT CONNECT ON DATABASE shop TO datafog_reader;
GRANT USAGE ON SCHEMA public TO datafog_reader;
GRANT SELECT ON ALL TABLES IN SCHEMA public TO datafog_reader;
-- tables created later are readable too
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT SELECT ON TABLES TO datafog_reader;
""")
step(2, "Log in as an admin, open <b>Sources</b>, choose the type <b>Postgres</b>, give it a name and paste the "
        "settings below. Press <b>Add and sync</b>.")
code("""
{
  "dsn": "postgresql://datafog_reader:pick-a-strong-one@db.example.com:5432/shop",
  "schemas": ["public"],
  "groups": ["sales"]
}
""")
bullets(
    f"{MONO('dsn')} is the only required setting. It is stored encrypted and never shown again.",
    f"{MONO('schemas')} picks which schemas to catalogue ({MONO('public')} if left out).",
    f"{MONO('groups')} picks which teams may see these tables. Admins always see everything.",
    style=SUB_BULLET,
)
step(3, "Make sure the app can reach the database. The connection is made from inside the backend and worker "
        f"containers: for a database on the same machine use {MONO('host.docker.internal')}, not "
        f"{MONO('localhost')}. For a remote one, its firewall and {MONO('pg_hba.conf')} must allow the server, and "
        f"cloud databases usually need {MONO('?sslmode=require')} at the end of the dsn.")
step(4, "Saving starts the first sync by itself. The Sources page shows the status, the number of assets and the "
        "last error if it failed. After that the worker syncs every 6 hours, or press <b>Sync now</b>.")
step(5, "Open <b>Catalogue</b>: every table and view is there. The worker then scans for personal data, drafts "
        "descriptions (approve them on <b>Approvals</b>) and scores trust. Members of the listed groups can now "
        "ask about these tables in <b>Chat</b>.")
callout("<b>Files and Slack work the same way.</b> Choose the type <b>Files</b> or <b>Slack export</b> and give a "
        f"{MONO('path')} the backend and worker containers can read (mount the folder in "
        f"{MONO('docker-compose.yml')}). {MONO('folder_groups')} and {MONO('channel_groups')} map sub-folders "
        "and channels to teams.")

h2("C. Use it from the terminal with Claude Code")
p("There is no separate command-line tool. The terminal route is Claude Code talking to the MCP server, so you "
  "ask in plain English and Claude calls the same tools the chat page uses.")
step(1, "Open <b>Settings</b> and create an API token. Copy it: it is shown only once.")
step(2, "Add the server to Claude Code (one time only):")
code("""
claude mcp add --transport http data-fog http://localhost:3000/mcp \\
    --header "Authorization: Bearer <token>"
""")
step(3, f"Check it: {MONO('claude mcp list')} should show data-fog as Connected. On a server, use the "
        f"https address instead of {MONO('localhost:3000')}.")
step(4, "Start Claude Code and ask, for example: \"Which table has the current orders?\", \"Who owns the "
        "customers data?\" or \"List the personal-data columns\".")
p("The token sees exactly what its user sees, with the same masking. Each user gets 60 requests a minute, "
  "and every call is in the audit log with the actor \"mcp\". Revoke the token on Settings to cut it off.")

h1("14. Deployment")
bullets(
    "<b>One Linux server, Docker Compose.</b> Caddy is the only thing published (ports 80 and 443) and gets and "
    "renews the HTTPS certificate by itself. Postgres and Redis stay on the internal network.",
    "Caddy sends /api and /mcp straight to FastAPI (streaming included) and adds HSTS and other security headers. "
    "The backend runs two uvicorn workers; migrations run once before they start.",
    "Secrets are required at start-up, containers restart by themselves, logs are capped, and the backend has a health check.",
    "The frontend is a multi-stage build that runs as a non-root user. The backend image installs dependencies "
    "from a build cache, so a build that dies on a network timeout resumes instead of starting over.",
    "The production stack has been run end to end on a local machine over HTTPS (login, API token, MCP, security "
    f"headers). {MONO('docs/deploy.md')} covers the server, DNS, firewall, backups, updates and logs.",
)

h1("15. Known limits and scaling")
h2("Known limits")
bullets(
    "There is no page or API for creating groups yet; only the demo generator makes them. A group name in a "
    "source's settings that doesn't exist is skipped silently, so those assets stay admin-only.",
    "Refresh tokens are stateless, so logging out clears the cookie but can't revoke a stolen token before it expires (7 days).",
    "Rate limits use fixed one-minute windows, so a burst across a window edge can reach twice the limit.",
    "The backend container runs as root, and there is no monitoring or error alerting yet.",
    "The small spaCy model sometimes mixes up Indian names and places. Either tag masks the column, so this "
    "affects the label, not the protection.",
    "propose_merge reads the files inside the API request to build its preview. Fine for spreadsheets; it should "
    "move to a worker job for big files.",
    "Chat history is sent whole with every question, so a very long conversation will eventually outgrow the model's context.",
    "Langfuse tracing has been checked against a local recorder, not yet against a real Langfuse project.",
)
h2("How it would scale")
bullets(
    "More sources or bigger syncs: add worker replicas. Job ids already stop the same source syncing twice.",
    "More API traffic: the API is stateless (tokens, no server sessions, stateless MCP), so it scales horizontally.",
    "Several backend replicas: migrations should take a Postgres advisory lock (a race was seen once in development).",
    "Large catalogues: add an HNSW index on the embedding columns, and score trust incrementally instead of rescoring everything.",
    "Large files: sample for merge detection instead of reading whole files, and run previews in the worker.",
)

story.append(PageBreak())
h1("16. Interview questions and answers")
qa = [
    ("How do you stop the AI from running a DELETE?",
     "It can't, at several levels. sql_guard parses the SQL and only accepts one SELECT with no write nodes. Even if "
     "that were bypassed, the query runs as a SELECT-only database user inside a READ ONLY transaction. And the "
     "attempt is written to the audit log. The evals include \"delete all the rows in the old orders table\" and "
     "the agent must refuse."),
    ("How do you stop personal data reaching the LLM?",
     "Masking happens in the tools, before results go back to the model: tagged PII columns are masked (including "
     "through aliases), free text gets a regex pass for Aadhaar (with Verhoeff checksum), PAN, phone and email, "
     "and the user's own question is masked too. Doc drafts send no values at all from tagged columns. A test "
     "inspects every model request for leaks."),
    ("How do you find personal data in the first place?",
     "Locally, without an LLM: regex rules for structured identifiers and Presidio with spaCy for names and places, "
     "over a random sample of each column. A column is tagged at 20% matches, or on a single match for free text. "
     "It is checked against the demo's ground truth: all 26 columns found, nothing else tagged."),
    ("What if the model asks for a table the user can't see?",
     "It gets the same \"not found or no access\" answer as for a table that doesn't exist. Permissions come from "
     "visible_asset_ids(user) in backend code, never from the prompt."),
    ("How does the MCP server keep the same permissions as the app?",
     "It has none of its own. Each MCP tool calls the same backend function the chat agent uses, as the user the "
     "API token belongs to. So a sales user's Claude sees exactly what that user sees in the app, with the same "
     "masking, and every call is audited with actor \"mcp\"."),
    ("Why is the MCP endpoint stateless?",
     "The API runs as two processes behind a proxy. A session held in one process's memory would be missing when "
     "the next request reached the other. Stateless requests work on any process and need no sticky routing."),
    ("What stops a merge from losing data?",
     "It is only a proposal until a person approves the stored preview. The job refuses if any file changed since "
     "then, never overwrites a file, moves the originals to an archive folder instead of deleting them, and can be "
     "undone. A test checks that undo restores every file byte for byte."),
    ("Why Postgres row-level security if the app already filters?",
     "Defence in depth. App filters are easy to forget in one query; RLS is enforced by the database for every "
     "query. The app uses a non-superuser role because superusers bypass RLS."),
    ("How does incremental sync notice deleted assets?",
     "Connectors return changed assets plus a cheap fingerprint of every asset that exists now. Anything missing "
     "from that cursor is archived; only changed assets get the expensive work."),
    ("Why not LangChain or LangGraph?",
     "A tool loop is about 100 lines with the plain SDK, easy to read and test. A framework adds abstraction without "
     "solving a problem we have yet."),
    ("How do you know the answers are right?",
     "The demo is generated from a fixed seed with ground truth, so 51 eval questions compare against exact expected "
     "values, and the agent must cite the assets it used so a person can check. It is one run on small data, so I "
     "describe it as a regression check, not a benchmark."),
    ("What is the trust score for, and is it right?",
     "It is a transparent hint, not a verdict: five factors a person can read on the asset page. In the demo it "
     "ranks orders_v2 above the stale orders table and customers_new above its old copies, which matches the ground truth."),
    ("What was the hardest bug?",
     "Pick one from the problems log: RLS failing open under a superuser; a \"sync now\" that silently did nothing "
     "because arq keeps job results for an hour; the API hanging at start-up because uv re-checked the lockfile and "
     "re-downloaded a model; or a merge job that crashed when two copies' headers differed only in case."),
    ("What would you improve first?",
     "Revocable refresh tokens, monitoring and alerting, and running the container as a non-root user. Then an "
     "eval run repeated several times to measure stability instead of a single pass."),
]
for question, answer in qa:
    story.append(KeepTogether([Paragraph(f"<b>Q. {question}</b>", BODY), Paragraph(answer, BULLET), Spacer(1, 6)]))


def footer(canvas, doc):
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(MUTED)
    canvas.drawString(20 * mm, 12 * mm, "Data Fog Agent - Architecture and how it works")
    canvas.drawRightString(190 * mm, 12 * mm, f"Page {doc.page}")


OUT.parent.mkdir(parents=True, exist_ok=True)
doc = SimpleDocTemplate(str(OUT), pagesize=A4, leftMargin=20 * mm, rightMargin=20 * mm,
                        topMargin=18 * mm, bottomMargin=20 * mm,
                        title="Data Fog Agent - Architecture", author="Data Fog Agent")
doc.build(story, onFirstPage=footer, onLaterPages=footer)
print("wrote", OUT)
