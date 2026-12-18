
import logging

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import HTMLResponse
from analyzer import analyze_pitch_deck

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Pitchly - AI Pitch Deck Analyzer",
    version="3.0.0"
)


HTML = r'''
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">

<title>Pitchly | AI Pitch Deck Analyzer</title>

<script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.7/dist/chart.umd.min.js"></script>

<link href="https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Manrope:wght@400;500;600;700;800&display=swap" rel="stylesheet">

<style>

:root {
    --navy: #192544;
    --muted: #68758d;
    --purple: #635bdb;
    --purple-dark: #5148c7;
    --purple-light: #f0efff;
    --border: #e5e9f2;
    --bg: #f5f6fc;
    --white: #ffffff;
    --green: #168c70;
    --red: #b65d48;
}

* {
    box-sizing: border-box;
}

html {
    scroll-behavior: smooth;
}

body {
    margin: 0;
    font-family: 'DM Sans', sans-serif;
    background: var(--bg);
    color: var(--navy);
    font-size: 16px;
    line-height: 1.65;
}

.layout {
    display: flex;
    min-height: 100vh;
}

/* SIDEBAR */

.sidebar {
    width: 255px;
    background: white;
    border-right: 1px solid var(--border);
    padding: 32px 22px;
    position: fixed;
    height: 100vh;
    z-index: 10;
}

.logo {
    font: 800 30px Manrope, sans-serif;
    letter-spacing: -1.5px;
}

.logo span {
    color: var(--purple);
}

.sub {
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 1.2px;
    color: #929bb0;
    margin: 8px 0 45px;
}

.nav {
    padding: 15px 16px;
    border-radius: 11px;
    color: var(--purple);
    background: var(--purple-light);
    font-size: 16px;
    font-weight: 700;
}

/* MAIN */

.main {
    margin-left: 255px;
    width: calc(100% - 255px);
    min-width: 0;
}

header {
    height: 76px;
    background: white;
    border-bottom: 1px solid var(--border);
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 0 45px;
    color: var(--muted);
    font-size: 15px;
}

header b {
    color: var(--navy);
    font-size: 16px;
}

.content {
    max-width: 1250px;
    padding: 48px 45px;
    margin: auto;
}

/* HEADINGS */

.eyebrow {
    color: var(--purple);
    font-size: 13px;
    font-weight: 800;
    letter-spacing: 1.8px;
}

h1 {
    font: 800 40px Manrope, sans-serif;
    line-height: 1.25;
    letter-spacing: -1.4px;
    margin: 14px 0;
    max-width: 850px;
}

h2 {
    font: 800 29px Manrope, sans-serif;
    margin: 12px 0;
}

h3 {
    font: 800 20px Manrope, sans-serif;
}

.muted {
    color: var(--muted);
    font-size: 16px;
    line-height: 1.8;
}

/* CARDS */

.card,
.panel,
.metric {
    background: white;
    border: 1px solid var(--border);
    border-radius: 17px;
    padding: 28px;
    margin-top: 24px;
    box-shadow: 0 5px 22px rgba(29,39,74,0.035);
}

.card > b {
    font-size: 20px;
    font-weight: 800;
}

/* UPLOAD */

.drop {
    border: 2px dashed #c7c6ef;
    background: #f8f7ff;
    border-radius: 16px;
    padding: 48px 25px;
    text-align: center;
    cursor: pointer;
    margin-top: 22px;
    transition: all 0.25s ease;
    color: var(--purple);
    font-size: 22px;
}

.drop:hover,
.drop.dragging {
    border-color: var(--purple);
    background: #f0efff;
    transform: translateY(-2px);
}

.drop:focus-visible {
    outline: 3px solid #aaa5ff;
    outline-offset: 4px;
}

.drop b {
    display: inline-block;
    font-size: 19px;
    color: var(--navy);
    margin-top: 12px;
}

.drop .muted {
    font-size: 14px;
}

/* BUTTONS */

.btn {
    width: 100%;
    border: none;
    background: linear-gradient(135deg, #7068e9, #554bc9);
    color: white;
    border-radius: 11px;
    padding: 17px 22px;
    font-size: 17px;
    font-weight: 800;
    margin-top: 20px;
    cursor: pointer;
    transition: all 0.25s ease;
    box-shadow: 0 5px 14px rgba(99,91,219,0.2);
}

.btn:hover:not(:disabled) {
    transform: translateY(-2px);
    box-shadow: 0 8px 20px rgba(99,91,219,0.3);
}

.btn:disabled {
    opacity: 0.55;
    cursor: not-allowed;
    box-shadow: none;
}

button:focus-visible {
    outline: 3px solid #aaa5ff;
    outline-offset: 4px;
}

/* FILE STATUS */

.file {
    font-size: 15px;
    font-weight: 600;
    margin-top: 16px;
    color: var(--green);
    overflow-wrap: anywhere;
}

.status {
    font-size: 15px;
    color: var(--muted);
    text-align: center;
    margin-top: 16px;
}

.error {
    display: none;
    background: #fff0f0;
    color: #a33;
    padding: 15px;
    border-radius: 10px;
    margin-top: 15px;
    font-size: 15px;
    overflow-wrap: anywhere;
}

/* RESULTS */

.results {
    display: none;
    margin-top: 45px;
}

.grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 20px;
    margin-top: 22px;
}

.metric {
    margin: 0;
    padding: 25px;
    transition: transform 0.2s ease, box-shadow 0.2s ease;
}

.metric:hover {
    transform: translateY(-4px);
    box-shadow: 0 10px 25px rgba(29,39,74,0.08);
}

.metric label {
    font-size: 15px;
    font-weight: 700;
    color: var(--muted);
}

.metric strong {
    display: block;
    font: 800 32px Manrope, sans-serif;
    margin-top: 13px;
    color: var(--purple);
}

.meta {
    font-size: 13px;
    color: var(--muted);
    margin-top: 7px;
}

/* CHARTS */

.charts {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 25px;
    margin-top: 22px;
}

.chartbox {
    height: 330px;
    position: relative;
    min-width: 0;
    padding: 15px;
    background: #fafaff;
    border: 1px solid var(--border);
    border-radius: 13px;
}

.panel h3 {
    font-size: 20px;
    margin: 0 0 15px;
    color: var(--navy);
}

/* CLAIMS */

.claim {
    border-top: 1px solid var(--border);
    padding: 19px 0;
    font-size: 15px;
    overflow-wrap: anywhere;
}

.claim b {
    display: block;
    font-size: 17px;
    color: var(--navy);
}

.evidence,
.note {
    background: #f6f7fc;
    padding: 15px;
    border-radius: 10px;
    margin-top: 12px;
    font-size: 14px;
    line-height: 1.8;
    color: #58647a;
    overflow-wrap: anywhere;
}

.conflict {
    background: #fff8f5;
    border: 1px solid #f2dfd7;
    padding: 19px;
    border-radius: 12px;
    margin: 15px 0;
    font-size: 15px;
}

.empty {
    font-size: 15px;
    color: var(--muted);
    padding: 12px 0;
}

.results > .panel {
    margin-top: 25px;
}

#again {
    margin-top: 30px;
}

/* RESPONSIVE */

@media(max-width: 950px) {
    .sidebar {
        width: 75px;
        padding: 25px 12px;
    }

    .logo {
        font-size: 20px;
    }

    .sub,
    .nav span {
        display: none;
    }

    .main {
        margin-left: 75px;
        width: calc(100% - 75px);
    }

    .content {
        padding: 30px 24px;
    }

    header {
        padding: 0 25px;
    }
}

@media(max-width: 650px) {
    .grid,
    .charts {
        grid-template-columns: 1fr;
    }

    .content {
        padding: 25px 15px;
    }

    header {
        padding: 0 15px;
        font-size: 13px;
    }

    header b {
        font-size: 13px;
    }

    h1 {
        font-size: 29px;
    }

    h2 {
        font-size: 24px;
    }

    .muted {
        font-size: 15px;
    }

    .chartbox {
        height: 280px;
    }

    .card,
    .panel {
        padding: 20px;
    }

    .drop {
        padding: 35px 15px;
    }
}

@media(prefers-reduced-motion: reduce) {
    *,
    *::before,
    *::after {
        scroll-behavior: auto !important;
        transition: none !important;
    }
}

</style>
</head>

<body>

<div class="layout">

<aside class="sidebar">
    <div class="logo">pitch<span>ly.</span></div>
    <div class="sub">PITCH DECK INTELLIGENCE</div>
    <div class="nav">▦ <span>Overview</span></div>
</aside>

<main class="main">

<header>
    <span>Workspace / Overview</span>
    <b>Pitchly Workspace</b>
</header>

<div class="content">

<div class="eyebrow">PITCH DECK INTELLIGENCE</div>

<h1>Turn your pitch deck into actionable business insights.</h1>

<p class="muted">
Upload a startup pitch deck to extract business metrics,
visualize claims, detect inconsistencies and review supporting evidence.
</p>

<section class="card">

<b>📄 Upload your startup pitch deck</b>

<p class="muted">
Upload your PDF and let Pitchly analyze your business claims.
PDF only · Maximum file size 15 MB
</p>

<div class="drop"
     id="drop"
     role="button"
     tabindex="0"
     aria-label="Choose or drop a PDF pitch deck">

    <div style="font-size:36px">☁️</div>

    <b>Drop your PDF here or browse files</b>

    <p class="muted">Select a PDF pitch deck from your computer</p>

    <input
        id="file"
        type="file"
        accept=".pdf,application/pdf"
        hidden
    >
</div>

<div class="file" id="fileName"></div>

<button class="btn" id="analyze" disabled>
Analyze pitch deck →
</button>

<div class="status" id="status" aria-live="polite"></div>
<div class="error" id="error" role="alert"></div>

</section>

<section class="results" id="results">

<div class="eyebrow">ANALYSIS REPORT</div>

<h2 id="company">Pitch deck insights</h2>

<p class="muted" id="slides"></p>

<div class="grid" id="summary"></div>

<div class="panel">

<h3>📊 Visual business summary</h3>

<p class="muted">
These charts count extracted claims. They do not compare
incompatible currencies, periods or user definitions.
</p>

<div class="charts">

    <div class="chartbox">
        <canvas id="categoryChart"></canvas>
    </div>

    <div class="chartbox">
        <canvas id="slideChart"></canvas>
    </div>

</div>

<div id="chartError" class="empty"></div>

</div>

<div class="panel">
    <h3>📌 Extracted business metrics</h3>
    <div id="claims"></div>
</div>

<div class="panel">
    <h3>⚠️ Inconsistency review</h3>
    <div id="conflicts"></div>
</div>

<div class="panel">
    <h3>💡 Additional observations</h3>
    <div id="notes"></div>
</div>

<div class="panel">
    <h3>🔍 Analysis limitations</h3>
    <div id="limitations"></div>
</div>

<button class="btn" id="again">
Analyze another pitch deck ↻
</button>

</section>

<p class="muted" style="text-align:center;margin-top:35px">
Pitchly · AI-assisted document analysis · Always verify claims against source slides.
</p>

</div>
</main>
</div>

<script>

const fileInput = document.getElementById('file');
const drop = document.getElementById('drop');
const analyze = document.getElementById('analyze');

let selected = null;
let categoryChart = null;
let slideChart = null;

function showError(message) {
    const error = document.getElementById('error');
    error.textContent = message;
    error.style.display = 'block';
}

function choose(file) {

    document.getElementById('error').style.display = 'none';

    if (!file) return;

    if (
        file.type !== 'application/pdf' &&
        !file.name.toLowerCase().endsWith('.pdf')
    ) {
        showError('Please select a PDF file.');
        return;
    }

    if (file.size > 15 * 1024 * 1024) {
        showError('PDF must be smaller than 15 MB.');
        return;
    }

    selected = file;

    document.getElementById('fileName').textContent =
        '✓ ' + file.name + ' - ' +
        (file.size / 1048576).toFixed(2) + ' MB';

    analyze.disabled = false;
}

drop.onclick = () => fileInput.click();

drop.onkeydown = event => {
    if (event.key === 'Enter' || event.key === ' ') {
        event.preventDefault();
        fileInput.click();
    }
};

fileInput.onchange = event => choose(event.target.files[0]);

drop.ondragover = event => {
    event.preventDefault();
    drop.classList.add('dragging');
};

drop.ondragleave = () => {
    drop.classList.remove('dragging');
};

drop.ondrop = event => {
    event.preventDefault();
    drop.classList.remove('dragging');
    choose(event.dataTransfer.files[0]);
};

function node(tag, cls, txt) {

    const element = document.createElement(tag);

    if (cls) element.className = cls;

    if (txt !== undefined) {
        element.textContent = txt;
    }

    return element;
}

function renderClaims(target, claims, label) {

    target.appendChild(node('p', 'muted', label));

    if (!claims.length) {

        target.appendChild(
            node('div', 'empty', 'No claims extracted.')
        );

        return;
    }

    claims.forEach(claim => {

        const div = node('div', 'claim');

        div.appendChild(
            node('b', '', claim.value || 'Value unavailable')
        );

        div.appendChild(
            node(
                'div',
                'meta',
                'Slide ' + (claim.slide ?? 'Unknown')
            )
        );

        if (claim.evidence) {

            div.appendChild(
                node('div', 'evidence', claim.evidence)
            );

        }

        target.appendChild(div);

    });
}

function renderCharts(metrics) {

    const chartError = document.getElementById('chartError');

    chartError.textContent = '';

    if (typeof Chart === 'undefined') {

        chartError.textContent =
            'Charts could not load. Check your internet connection.';

        return;
    }

    try {

        const categories = [
            ['Revenue', 'revenue'],
            ['Users / Customers', 'users'],
            ['Funding Ask', 'funding_ask']
        ];

        const counts = categories.map(
            item => (metrics[item[1]] || []).length
        );

        if (categoryChart) categoryChart.destroy();
        if (slideChart) slideChart.destroy();

        categoryChart = new Chart(
            document.getElementById('categoryChart'),
            {
                type: 'doughnut',

                data: {
                    labels: categories.map(item => item[0]),

                    datasets: [{
                        data: counts,

                        backgroundColor: [
                            '#635bdb',
                            '#25a789',
                            '#e4a34b'
                        ],

                        borderWidth: 0,
                        hoverOffset: 8
                    }]
                },

                options: {
                    responsive: true,
                    maintainAspectRatio: false,

                    plugins: {
                        legend: {
                            position: 'bottom'
                        },

                        title: {
                            display: true,
                            text: 'Claims by category',
                            font: {
                                size: 16,
                                weight: 'bold'
                            }
                        }
                    }
                }
            }
        );

        const bySlide = {};

        categories.forEach(([, key]) => {

            (metrics[key] || []).forEach(claim => {

                if (
                    claim.slide !== null &&
                    claim.slide !== undefined
                ) {

                    const slide = Number(claim.slide);

                    if (Number.isFinite(slide)) {

                        bySlide[slide] =
                            (bySlide[slide] || 0) + 1;

                    }
                }

            });

        });

        const slideNumbers = Object.keys(bySlide)
            .map(Number)
            .sort((a, b) => a - b);

        slideChart = new Chart(
            document.getElementById('slideChart'),
            {
                type: 'bar',

                data: {

                    labels: slideNumbers.map(
                        number => 'Slide ' + number
                    ),

                    datasets: [{
                        label: 'Extracted claims',

                        data: slideNumbers.map(
                            number => bySlide[number]
                        ),

                        backgroundColor: '#8179e8',
                        borderRadius: 7
                    }]
                },

                options: {

                    responsive: true,
                    maintainAspectRatio: false,

                    plugins: {

                        legend: {
                            display: false
                        },

                        title: {
                            display: true,
                            text: 'Claims found per slide',
                            font: {
                                size: 16,
                                weight: 'bold'
                            }
                        }
                    },

                    scales: {

                        y: {
                            beginAtZero: true,

                            ticks: {
                                precision: 0
                            }
                        }

                    }
                }
            }
        );

        if (!counts.some(count => count > 0)) {

            chartError.textContent =
                'No business claims were found to visualize.';

        }

    } catch (error) {

        console.error('Chart error:', error);

        chartError.textContent =
            'Unable to display charts. Extracted metrics are still available below.';

    }
}

function render(data) {

    const metrics = data.extracted_metrics || {};

    const categories = [
        ['Revenue', 'revenue'],
        ['Users / Customers', 'users'],
        ['Funding Ask', 'funding_ask']
    ];

    document.getElementById('results').style.display = 'block';

    document.getElementById('company').textContent =
        metrics.company_name || 'Pitch deck insights';

    document.getElementById('slides').textContent =
        (data.slides_with_text || 0) +
        ' slides containing selectable text analyzed';

    const summary = document.getElementById('summary');

    summary.replaceChildren();

    categories.forEach(([label, key]) => {

        const box = node('div', 'metric');

        box.appendChild(
            node('label', '', label)
        );

        box.appendChild(
            node(
                'strong',
                '',
                (metrics[key] || []).length + ' claims'
            )
        );

        box.appendChild(
            node('div', 'meta', 'Found in source slides')
        );

        summary.appendChild(box);

    });

    const claims = document.getElementById('claims');

    claims.replaceChildren();

    categories.forEach(([label, key]) => {

        renderClaims(
            claims,
            metrics[key] || [],
            label
        );

    });

    renderCharts(metrics);

    const conflicts = document.getElementById('conflicts');

    conflicts.replaceChildren();

    if (!(data.inconsistencies || []).length) {

        conflicts.appendChild(
            node(
                'div',
                'note',
                'No differing values were detected. This does not guarantee that every claim is consistent.'
            )
        );

    }

    (data.inconsistencies || []).forEach(conflict => {

        const div = node('div', 'conflict');

        div.appendChild(
            node(
                'b',
                '',
                (conflict.metric || 'Metric') + ' - Review required'
            )
        );

        div.appendChild(
            node('p', '', conflict.message || '')
        );

        (conflict.claims || []).forEach(claim => {

            div.appendChild(
                node(
                    'div',
                    'claim',
                    (claim.value || 'Unknown value') +
                    ' - Slide ' + (claim.slide ?? 'Unknown')
                )
            );

            if (claim.evidence) {

                div.appendChild(
                    node('div', 'evidence', claim.evidence)
                );

            }

        });

        conflicts.appendChild(div);

    });

    const notes = document.getElementById('notes');

    notes.replaceChildren();

    (metrics.notes || []).forEach(note => {

        notes.appendChild(
            node('div', 'note', note)
        );

    });

    if (!notes.childNodes.length) {

        notes.appendChild(
            node('div', 'empty', 'No additional observations.')
        );

    }

    const limitations = document.getElementById('limitations');

    limitations.replaceChildren();

    (data.limitations || []).forEach(note => {

        limitations.appendChild(
            node('div', 'note', note)
        );

    });

    document.getElementById('results').scrollIntoView({
        behavior: 'smooth'
    });

}

analyze.onclick = async () => {

    if (!selected) return;

    const formData = new FormData();

    formData.append('file', selected);

    analyze.disabled = true;
    analyze.textContent = 'Analyzing your pitch deck...';

    document.getElementById('status').textContent =
        'Reading slides and extracting business metrics...';

    document.getElementById('error').style.display = 'none';

    try {

        const response = await fetch('/analyze', {
            method: 'POST',
            body: formData
        });

        const data = await response.json();

        if (!response.ok) {

            throw new Error(
                data.detail || 'Analysis failed.'
            );

        }

        render(data);

        document.getElementById('status').textContent =
            '✓ Analysis completed successfully.';

    } catch (error) {

        console.error(error);

        showError(
            error.message || 'Something went wrong.'
        );

        document.getElementById('status').textContent = '';

    } finally {

        analyze.disabled = !selected;

        analyze.textContent = 'Analyze pitch deck →';

    }

};

document.getElementById('again').onclick = () => {

    selected = null;

    fileInput.value = '';

    document.getElementById('fileName').textContent = '';

    document.getElementById('error').style.display = 'none';

    document.getElementById('status').textContent = '';

    analyze.disabled = true;

    if (categoryChart) {

        categoryChart.destroy();
        categoryChart = null;

    }

    if (slideChart) {

        slideChart.destroy();
        slideChart = null;

    }

    document.getElementById('chartError').textContent = '';

    document.getElementById('results').style.display = 'none';

    window.scrollTo({
        top: 0,
        behavior: 'smooth'
    });

};

</script>

</body>
</html>
'''


@app.get("/", response_class=HTMLResponse)
def home():
    return HTML


@app.post("/analyze")
async def analyze(file: UploadFile = File(...)):

    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Please upload a PDF file."
        )

    content = await file.read()

    if not content:
        raise HTTPException(
            status_code=400,
            detail="The uploaded file is empty."
        )

    if len(content) > 15 * 1024 * 1024:
        raise HTTPException(
            status_code=413,
            detail="PDF must be smaller than 15 MB."
        )

    try:

        return analyze_pitch_deck(content)

    except ValueError as exc:

        logger.exception("PDF validation or extraction failed")

        raise HTTPException(
            status_code=422,
            detail=str(exc)
        ) from exc

    except Exception as exc:

        logger.exception("Pitch deck analysis failed")

        raise HTTPException(
            status_code=500,
            detail=f"Analysis failed: {str(exc)}"
        ) from exc
