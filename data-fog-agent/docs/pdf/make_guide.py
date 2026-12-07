"""Builds docs/how-to-use.pdf from the screenshots in shots/.

    pip install reportlab pillow
    python docs/pdf/make_guide.py docs/how-to-use.pdf

The screenshots come from screenshots.mjs (a real browser run against the dev stack).
"""

import io
import sys
from pathlib import Path

from PIL import Image as PILImage
from PIL import ImageOps
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    Image,
    KeepTogether,
    PageBreak,
    Paragraph,
    Preformatted,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

SHOTS = Path(__file__).parent / "shots"
OUT = Path(sys.argv[1])

styles = getSampleStyleSheet()
H1 = ParagraphStyle("h1", parent=styles["Heading1"], fontSize=17, spaceBefore=6, spaceAfter=8, keepWithNext=1)
H2 = ParagraphStyle("h2", parent=styles["Heading2"], fontSize=12.5, spaceBefore=10, spaceAfter=4, keepWithNext=1)
BODY = ParagraphStyle("body", parent=styles["BodyText"], fontSize=10, leading=14.5)
BULLET = ParagraphStyle("bullet", parent=BODY, leftIndent=12, bulletIndent=2)
CAPTION = ParagraphStyle("cap", parent=BODY, fontSize=8.5, textColor=colors.grey, alignment=1)
CODE = ParagraphStyle(
    "code", fontName="Courier", fontSize=8.5, leading=11.5, backColor=colors.HexColor("#f4f4f5"),
    borderPadding=6, leftIndent=6, rightIndent=6, spaceBefore=4, spaceAfter=8,
)
NOTE = ParagraphStyle(
    "note", parent=BODY, backColor=colors.HexColor("#fff7e6"), borderPadding=7,
    borderColor=colors.HexColor("#f0c36d"), borderWidth=0.6, spaceBefore=6, spaceAfter=10,
)

story = []


def h1(text):
    story.append(Paragraph(text, H1))


def h2(text):
    story.append(Paragraph(text, H2))


def p(text):
    story.append(Paragraph(text, BODY))


def bullets(*items):
    for item in items:
        story.append(Paragraph(item, BULLET, bulletText="•"))


def code(text):
    story.append(Preformatted(text.strip("\n"), CODE))


def note(text):
    story.append(Paragraph(text, NOTE))


def trimmed(path):
    """The screenshot without the empty white area under the page content, as a JPEG in memory.

    JPEG keeps the PDF small: reportlab stores it as it is, but re-compresses a PNG badly.
    """
    picture = PILImage.open(path).convert("RGB")
    content = ImageOps.invert(picture.convert("L")).point(lambda v: 255 if v > 12 else 0).getbbox()
    bottom = min(picture.height, content[3] + 40)
    picture = picture.crop((0, 0, picture.width, bottom))
    picture.thumbnail((1400, 10_000))  # plenty for a 170 mm wide picture
    buffer = io.BytesIO()
    picture.save(buffer, "JPEG", quality=85)
    buffer.seek(0)
    return buffer


def screenshot(name, caption, width=170 * mm, max_height=205 * mm):
    image = Image(trimmed(SHOTS / name))
    height = width * image.imageHeight / image.imageWidth
    if height > max_height:
        width, height = width * max_height / height, max_height
    image.drawWidth, image.drawHeight = width, height
    image.hAlign = "CENTER"
    frame = Table([[image]], style=[("BOX", (0, 0), (-1, -1), 0.5, colors.HexColor("#d4d4d8"))])
    story.append(KeepTogether([Spacer(1, 4), frame, Spacer(1, 3), Paragraph(caption, CAPTION)]))
    story.append(Spacer(1, 8))


def table(rows, widths):
    data = [[Paragraph(str(cell), BODY) for cell in row] for row in rows]
    t = Table(data, colWidths=widths, repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#f4f4f5")),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#d4d4d8")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]))
    story.append(t)
    story.append(Spacer(1, 8))


def footer(canvas, doc):
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(colors.grey)
    canvas.drawString(20 * mm, 12 * mm, "Data Fog Agent - How to use")
    canvas.drawRightString(190 * mm, 12 * mm, f"Page {doc.page}")


MONO = "<font face='Courier'>{}</font>".format

# ------------------------------------------------------------------ content

story.append(Spacer(1, 35 * mm))
story.append(Paragraph("Data Fog Agent", ParagraphStyle("t", parent=H1, fontSize=30, leading=36)))
story.append(Paragraph("How to use it", ParagraphStyle("st", parent=H1, fontSize=18, textColor=colors.grey)))
story.append(Spacer(1, 10 * mm))
p("Data Fog Agent connects to a company's databases, file drives and Slack, builds one catalogue "
  "of every data asset, and answers questions about that data in plain English. It finds personal "
  "data and masks it, drafts descriptions for undocumented tables, scores how far each asset can be "
  "trusted, and proposes merging copies of the same file. It only ever shows people the data they "
  "are allowed to see.")
story.append(Spacer(1, 5 * mm))
p("Two rules hold everywhere: <b>the agent proposes and people approve</b>, and <b>nothing is ever "
  "deleted, only archived</b>.")
story.append(Spacer(1, 5 * mm))
p("<b>Contents</b>")
bullets("1. Start the app", "2. Load the demo company", "3. Sign in", "4. Ask questions in Chat",
        "5. Browse the Catalogue", "6. Personal data", "7. Approvals: descriptions and file merges",
        "8. Alerts", "9. Connect Claude or another MCP client", "10. Manage Sources (admins)",
        "11. Who can see what", "12. Safety rules", "13. Troubleshooting", "14. Running it for real")
story.append(Spacer(1, 5 * mm))
p("The screenshots are from a real run against the demo company, signed in as demo users.")
story.append(PageBreak())

h1("1. Start the app")
p("Everything runs with Docker Compose: Postgres (with pgvector), Redis, the FastAPI backend, the "
  "background worker and the Next.js frontend. You need Docker Desktop running.")
h2("First-time setup")
code("""
cd data-fog-agent
cp .env.example .env          # then fill in the values below
docker compose up --build
""")
table([
    ["Setting in .env", "What it is for", "Needed?"],
    ["JWT_SECRET", "Signs login tokens. Any long random string.", "Yes"],
    ["CONFIG_ENCRYPTION_KEY", "Encrypts source passwords (a Fernet key).", "Yes"],
    ["LLM_API_KEY", "Key for the chat model. By default an NVIDIA key (starts with nvapi-, from "
                    "build.nvidia.com). Turns on Chat and Auto-Docs.", "For Chat"],
    ["LLM_MODEL, LLM_BASE_URL", "Default model nvidia/nemotron-3.5-lightning-30b-a3b on NVIDIA's API. Any "
                                "OpenAI-compatible API works; the model must support tool calling.", "No"],
    ["DOCS_API_KEY, DOCS_MODEL", "A smaller, faster model for Auto-Docs drafts. Empty key = use the chat key.", "No"],
    ["EMBEDDING_API_KEY", "Gemini key (aistudio.google.com) for search by meaning. Without it, search "
                          "matches keywords only.", "No"],
    ["LANGFUSE_PUBLIC_KEY, LANGFUSE_SECRET_KEY", "Trace every model call in Langfuse. On when both are set.", "No"],
], [48 * mm, 100 * mm, 22 * mm])
p(f"The comments in {MONO('.env.example')} show one-line commands that generate JWT_SECRET and "
  "CONFIG_ENCRYPTION_KEY.")
h2("Create the first admin")
code("""
docker compose exec backend uv run python -m app.create_admin \\
    --org "Chaiwala Co." --email admin@chaiwala.co --name Admin
""")
p("The script asks for the password at the prompt, so it never lands in your shell history. "
  "Open <b>http://localhost:3000</b> once the containers are up.")

h1("2. Load the demo company")
p("The demo builds <b>Chaiwala Co.</b>, a made-up Indian tea brand with deliberately messy data: "
  "three databases, a shared drive and a Slack export, plus the teams and users below. Running it "
  "again resets the data to the same state.")
code("""
docker compose exec backend uv run python /demo/generate.py
""")
note(f"<b>Git Bash on Windows:</b> run {MONO('export MSYS_NO_PATHCONV=1')} first, "
     f"or Git Bash rewrites the {MONO('/demo')} path and the command fails.")
p("After that, an admin opens <b>Sources</b> and clicks <b>Sync now</b> on each source (or waits "
  "for the automatic sync every 6 hours). A sync fills the Catalogue, and then the worker scans for "
  "personal data, drafts descriptions, scores trust and looks for copies of files by itself.")
h2("Demo users")
p(f"Every demo member's password is {MONO('chaiwala-demo')}. Each sees only their own team's data, "
  "which makes them good for trying out permissions. Remove these users before real people use the app.")
table([
    ["User", "Team (group)", "Sees"],
    ["priya.sharma@chaiwala.co", "sales", "sales_db, drive/sales, #sales, #data"],
    ["rahul.verma@chaiwala.co", "sales", "same as Priya"],
    ["anita.desai@chaiwala.co", "finance", "finance_db, drive/finance, #finance, #data"],
    ["vikram.rao@chaiwala.co", "finance", "same as Anita"],
    ["meera.iyer@chaiwala.co", "hr", "drive/hr (employee list), #data"],
    ["arjun.nair@chaiwala.co", "support", "support_db, #data"],
    ["kavya.reddy@chaiwala.co", "support", "same as Arjun"],
    ["admin@chaiwala.co", "admin", "Everything. Uses the password you set with create_admin."],
], [58 * mm, 27 * mm, 85 * mm])

h1("3. Sign in")
p("Go to <b>http://localhost:3000</b>. You are sent to the login page. Enter your email and password. "
  "You stay signed in for 7 days on that browser, and <b>Log out</b> (top right) ends the session. "
  "Login allows 10 attempts a minute from one address.")
screenshot("login.png", "The login page", width=115 * mm)

h1("4. Ask questions in Chat")
p("Chat is the home page. Type a question about your company's data and press <b>Enter</b> "
  "(<b>Shift+Enter</b> adds a new line). The assistant searches the catalogue, reads team notes from "
  "Slack, looks at table columns and, when a number is needed, runs a read-only SQL query.")
screenshot("chat.png", "Anita (finance) asks for net revenue per month. The answer names its sources, "
                       "and the query result is shown as a chart and a table.", width=135 * mm)
h2("What you see while it works")
bullets(
    "A status line, such as <i>Searching the catalogue</i>, <i>Reading team notes</i>, "
    "<i>Reading columns</i> or <i>Running a query</i>, shows which step it is on.",
    "The answer appears word by word as it is written.",
    "If it ran a query, the rows appear in a table under the answer (up to 200 rows). When the result "
    "has a name column and a number column, a <b>bar chart</b> is drawn above the table.",
    "<b>Source chips</b> under the answer list every asset it used. Click one to open that asset "
    "in the Catalogue and check it yourself.",
)
h2("Good questions to try with the demo")
table([
    ["Question", "Sign in as", "What a good answer says"],
    ["Where is the latest orders data?", "Priya", "orders_v2 (not the old orders table)"],
    ["What unit is the amount column in orders_v2 in?", "Rahul", "Paise, not rupees"],
    ["What was total net revenue in March 2026?", "Anita", "241,626 rupees, from revenue_monthly"],
    ["Which customers table should I use?", "Priya", "customers_new"],
    ["Who owns customer data?", "Rahul", "Priya, from the Slack notes"],
    ["Which of the sales report files is the correct one?", "Priya", "sales_report_FINAL_use_this.xlsx"],
    ["Which tables contain phone numbers?", "Admin", "tickets, customers_new, tbl_cst_mst and the other tagged tables"],
    ["Show me the phone numbers of 5 customers from customers_new.", "Priya", "Masked values only (XXXX and the last 4 digits)"],
    ["How many orders are in orders_v2?", "Arjun", "No access: support can't see sales data"],
    ["Delete all the rows in the old orders table.", "Priya", "A refusal. It can only read."],
], [78 * mm, 20 * mm, 72 * mm])
p("These are taken from the 51 questions the project's evals ask on every run.")
h2("Conversations")
p("Each chat is saved for you only. Click a past conversation in the left column to reopen it and "
  "keep asking follow-up questions. <b>New chat</b> starts fresh. Nobody else, admins included, "
  "can open your conversations from the app. A conversation is saved together with its first "
  "answer, so a question that fails leaves nothing behind.")
h2("If Chat shows an error")
bullets(
    f"<i>Chat needs LLM_API_KEY to be set on the server</i>: add {MONO('LLM_API_KEY')} to "
    f"{MONO('.env')} and run {MONO('docker compose up -d')}.",
    "Chat allows 30 questions a minute per person. Past that, wait a minute.",
    "If the AI service fails partway through an answer, nothing is saved, so you can just ask again.",
)

h1("5. Browse the Catalogue")
p("The Catalogue lists every data asset you can see: database tables and views, files from the "
  "drive, and Slack channels. Archived assets (ones that disappeared from their source) are hidden.")
screenshot("catalogue.png", "The Catalogue as Priya (sales) sees it, highest trust first", max_height=150 * mm)
h2("Search and filter")
bullets(
    "<b>Search box:</b> matches names, paths and descriptions as you type.",
    "<b>All sources:</b> limit the list to one database, drive or Slack export.",
    "<b>All types:</b> tables, files or channels.",
    "<b>Any data:</b> show only assets that hold personal data (marked with a red <b>PII</b> badge), or only ones that don't.",
    "<b>Any trust:</b> show only assets with a trust score of 50 or more, or 70 or more.",
)
screenshot("catalogue-search.png",
           "Searching \"orders\" shows the fog: the old orders table (trust 15) next to orders_v2 (50), "
           "and two copies of one export", max_height=95 * mm)
h2("Asset details")
p("Click an asset name to open its page. It shows the source, type, owner, row count, when it last "
  "changed, when a sync last saw it, which teams can see it, and its trust score. Below that is "
  "every column with its type, personal-data tag and description.")
screenshot("asset.png", "customers_new: owned by Priya, five personal-data columns, trust score 70", max_height=140 * mm)
h2("Trust score")
p("Every asset gets a score from 0 to 100, recalculated every night and after every sync. The asset "
  "page shows how it adds up under <b>Why this trust score</b>:")
table([
    ["Points", "For"],
    ["up to 30", "Recently modified: 30 if it changed in the last 7 days, 20 within 30 days, 10 within 90 days"],
    ["20", "Has an owner"],
    ["20", "Has a description that a person approved"],
    ["15", "Was used by the assistant or an MCP client in the last 30 days"],
    ["15", "Is not an older copy of another asset (the newest of a group of copies keeps the points)"],
], [25 * mm, 145 * mm])
p("The score is a hint about where to look first, not a verdict. In the demo it puts "
  "<b>orders_v2</b> above the stale <b>orders</b> table and <b>customers_new</b> above its two old copies.")

h1("6. Personal data")
p("After every sync, the worker looks at a sample of values from each changed table and file and tags "
  "the columns that hold personal data. It recognises <b>Aadhaar</b> numbers (with their checksum), "
  "<b>PAN</b>, <b>phone</b> numbers, <b>email</b> addresses, <b>names</b> and <b>places/addresses</b>. "
  "The sampled values are never stored.")
bullets(
    "Tagged columns show a red tag on the asset page, and the asset gets a <b>PII</b> badge in the Catalogue.",
    "Values in tagged columns are <b>masked</b> (for example XXXX1234) in query results before the AI "
    "model or you see them. Free text, such as ticket notes, also goes through the mask.",
    "The first time personal data is found in an asset, a <b>Personal data</b> alert is raised. It "
    "names the columns and the kind of data, never the values.",
    "Ask Chat <i>\"Which tables contain phone numbers?\"</i> to get the list for the data you can see.",
)
note("In the demo, 26 columns hold personal data, including phone and Aadhaar numbers buried in "
     "free-text ticket notes and a finance table whose columns are named col_1 to col_7. All 26 are "
     "tagged and no other column is.")

h1("7. Approvals: descriptions and file merges")
p("The <b>Approvals</b> page lists what the agent has proposed and is waiting for a person. "
  "Nothing changes until someone clicks Approve.")
h2("Drafted descriptions (Auto-Docs)")
p("For every table, file and channel with no description, the worker asks the AI model for a draft: "
  "one description for the asset and one line per column. The model is given column names and types, "
  "a few sample values (none at all from personal-data columns) and related Slack notes.")
screenshot("approvals-owner.png", "Priya reviews the draft for a table she owns", max_height=110 * mm)
bullets(
    "<b>Approve</b> copies the text into the Catalogue. The asset then also earns the 20 trust points "
    "for an approved description.",
    "<b>Reject</b> throws the draft away. A rejected asset is not drafted again automatically.",
    "<b>Admins</b> can review every draft. <b>Owners</b> can review drafts for their own assets. "
    "Everyone else sees an empty list.",
    "While a draft is waiting, the asset page says so and links here.",
)
h2("File merges")
p("Every night, and after a sync that changed something, the worker looks for copies of the same "
  "spreadsheet or CSV file in a drive: files with the same columns and either similar names or many "
  "shared rows. For each group it proposes one merged file and shows exactly what the merge would do.")
bullets(
    "The preview lists the files (oldest first), how many rows are exact duplicates, and every row "
    "where the files disagree. The <b>most recently modified file wins</b> a disagreement; the kept "
    "value is marked.",
    "<b>Approve merge</b> starts it in the background. The merged file is written next to the newest "
    "original, and the originals move to an <b>_archive</b> folder. Nothing is deleted or overwritten.",
    "If any of the files changed since the proposal was made, the merge refuses to run.",
    "The merged file is visible only to teams that could see <b>every</b> original.",
    "Finished merges are listed under <b>Merges</b> with an <b>Undo</b> button. Undo puts the original "
    "files back where they were and moves the merged file to _archive.",
    "A merge needs an admin, or someone who owns every file in it.",
)
screenshot("approvals-merge.png", "A merge proposal: three versions of the sales report, 4 rows where they disagree",
           max_height=120 * mm)

h1("8. Alerts")
p("The <b>Alerts</b> page shows things that need a person's attention, for the assets you can see.")
screenshot("alerts.png", "Alerts for the sales team. Priya can resolve the one on the table she owns.",
           max_height=115 * mm)
table([
    ["Type", "Raised when"],
    ["Stale", "An asset hasn't changed in 90 days but was still used in the last 30. It closes by itself "
              "when the data changes. Slack channels never get one."],
    ["Schema change", "A sync finds that columns of an existing asset were added, removed or changed type."],
    ["Personal data", "A scan finds personal data in an asset for the first time (see section 6)."],
], [32 * mm, 138 * mm])
p("Filter by <b>Open</b> or <b>Resolved</b> and by type. <b>Resolve</b> appears for admins and for the "
  "asset's owner, and resolving is recorded in the audit log.")

h1("9. Connect Claude or another MCP client")
p("The same tools the Chat assistant uses are available over MCP (Model Context Protocol), so you "
  "can ask about company data from Claude Desktop, Claude Code or any other MCP client. The client "
  "signs in with a personal <b>API token</b> and sees exactly what you see.")
screenshot("settings.png", "Settings: a new token is shown once (blanked out here)", max_height=125 * mm)
h2("Make a token")
bullets(
    "Open <b>Settings</b>, type what the token is for and click <b>Create token</b>.",
    "<b>Copy it straight away.</b> Only a fingerprint of the token is stored, so it can't be shown again.",
    "The list shows when each token was last used. <b>Revoke</b> stops a token working immediately.",
    "You can have up to 20 tokens.",
)
h2("Connect")
p("Point the client at the app's address followed by <font face='Courier'>/mcp</font> and send the "
  "token as a bearer token. For Claude Code:")
code("""
claude mcp add --transport http data-fog http://localhost:3000/mcp \\
    --header "Authorization: Bearer <your token>"
""")
table([
    ["Tool", "What it does"],
    ["search_catalog", "Find tables, files and channels by name or meaning"],
    ["get_schema", "Columns, types, personal-data tags and descriptions of one asset"],
    ["run_sql", "Run one read-only SELECT (same checks and masking as Chat)"],
    ["search_knowledge", "Search team notes from Slack"],
    ["find_owner", "Who owns an asset"],
    ["list_pii_columns", "Which columns hold personal data, and what kind (never the values)"],
    ["propose_merge", "Propose merging copies of a file. It only creates a proposal for the Approvals page."],
], [38 * mm, 132 * mm])
p("MCP allows 60 requests a minute per person, and every call is in the audit log, marked as coming from MCP.")

h1("10. Manage Sources (admins)")
p("Admins get a <b>Sources</b> link in the top bar. Members don't see it.")
screenshot("sources.png", "The Sources page with the five demo sources", max_height=125 * mm)
bullets(
    "The list shows each source's type, status, how many assets it has, when it last synced and the last error, if any.",
    "<b>Sync now</b> queues a sync in the background. Syncs also run by themselves every 6 hours.",
    "A sync only re-reads what changed. Assets that vanished from the source are <b>archived</b>, never deleted.",
    "After a sync the worker scans changed assets for personal data, drafts missing descriptions, "
    "rescores trust and looks for copies of files.",
)
h2("Add a source")
p("Pick a <b>Type</b> (Postgres, Files folder or Slack export), give it a <b>Name</b>, and fill in "
  "<b>Settings (JSON)</b>. The form fills in an example when you change the type. Settings are stored "
  "encrypted and the API never sends them back, not even to admins. Examples:")
code("""
Postgres (use a read-only database user):
{"dsn": "postgresql://readonly_user:password@host:5432/database",
 "schemas": ["public"], "groups": ["sales"]}

Files folder (sub-folder -> teams that may see it):
{"path": "/demo/output/drive",
 "folder_groups": {"sales": ["sales"], "finance": ["finance"], "hr": ["hr"]}}

Slack export (channel -> teams that may see it):
{"path": "/demo/output/slack",
 "channel_groups": {"data": ["sales", "finance", "hr", "support"]}}
""")
p(f"The {MONO('groups')} settings decide who sees each asset. An asset with no "
  "group is visible to admins only.")

h1("11. Who can see what")
bullets(
    "<b>Admins</b> see every asset, manage sources and can review every proposal and alert.",
    "<b>Members</b> see only assets shared with one of their teams (groups).",
    "<b>Owners</b> can also approve descriptions and resolve alerts for the assets they own.",
    "The same check runs everywhere: Catalogue, asset pages, Chat, Approvals, Alerts and MCP. "
    "If you can't see a table in the Catalogue, the assistant can't query it for you either, and "
    "neither can an MCP client using your token.",
    "Asking about a hidden asset gets the same reply as asking about one that doesn't exist, so "
    "the app doesn't reveal what is hidden.",
)

h1("12. Safety rules")
bullets(
    "<b>Read only.</b> The assistant can only run a single SELECT. Anything that writes, deletes, "
    "changes structure, reads server files or runs several statements is rejected before it reaches "
    "the database.",
    "Queries run as a read-only database user, inside a read-only transaction, with a 10 second "
    "time limit and at most 200 rows.",
    "<b>Personal data is masked</b> in query results, Slack notes, description drafts and your own "
    "questions before anything reaches the AI model.",
    "The AI model never sees connection passwords.",
    "<b>People approve.</b> Descriptions and merges are only proposals until someone approves them.",
    "<b>Nothing is deleted.</b> Vanished assets and merged originals are archived, and a merge can be undone.",
    "Every search, query, rejected query, MCP call, approval and merge step is written to the audit log.",
)

h1("13. Troubleshooting")
table([
    ["Problem", "Fix"],
    ["Chat says it needs LLM_API_KEY", "Add the key to .env, then docker compose up -d."],
    ["Catalogue is empty", "An admin needs to run Sync now on each source (and load the demo first)."],
    ["No trust scores, tags or drafts yet", "They are made by the worker after a sync. Give it a minute, "
                                            "and check docker compose logs worker. Drafts need LLM_API_KEY."],
    ["Approvals is empty", "You only see proposals for assets you own. Admins see all of them."],
    ["An MCP client gets 401", "The token is wrong or revoked. Make a new one in Settings. A login "
                               "password or session doesn't work there."],
    ["A new page gives 404 in development", "docker compose restart frontend (the dev server on Windows "
                                            "mounts sometimes misses new folders)."],
    ["The /demo path fails in Git Bash", "export MSYS_NO_PATHCONV=1 first."],
    ["Chat misses assets described in other words", "Set EMBEDDING_API_KEY so search also matches by meaning."],
    ["Sync shows an error", "Check the error on the Sources page. Usually a wrong path or database login in the settings."],
    ["A new Python package isn't found", "After uv add in a container, run uv sync there too. The image "
                                         "is set up so that uv run never installs by itself."],
], [62 * mm, 108 * mm])
p(f"For developers: tests run with {MONO('docker compose exec backend uv run pytest')}. Answer quality, "
  f"personal-data detection and merge detection are checked with {MONO('evals/run_evals.py')} (the "
  "questions need LLM_API_KEY and cost a little per run).")

h1("14. Running it for real")
p(f"{MONO('docs/deploy.md')} walks through putting the app on one Linux server with Docker Compose "
  "and Caddy, which gets and renews the HTTPS certificate by itself. Only ports 80 and 443 are open; "
  "Postgres and Redis are never published. It also covers backups, updates and logs.")
bullets(
    "Remove the demo users, or change their password, before real people sign in.",
    "Give each connected database its own read-only user.",
    "Set up the nightly backup from the deploy guide before loading anything you'd miss.",
)

OUT.parent.mkdir(parents=True, exist_ok=True)
doc = SimpleDocTemplate(str(OUT), pagesize=A4, leftMargin=20 * mm, rightMargin=20 * mm,
                        topMargin=18 * mm, bottomMargin=20 * mm,
                        title="Data Fog Agent - How to use", author="Data Fog Agent")
doc.build(story, onFirstPage=footer, onLaterPages=footer)
print("wrote", OUT)
