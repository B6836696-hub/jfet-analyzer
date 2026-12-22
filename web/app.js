/* FET Bias & Q-Point Analyzer — Lab 06 interactive Web UI.
   All physics comes from /api/analyze (src/fet_core.py); this file only
   renders inputs, the bias schematic, and the two engineering graphs. */

const $ = (id) => document.getElementById(id);
const fmt = (v, d = 3) => (v === null || v === undefined || !isFinite(v)) ? '—' : Number(v).toFixed(d);
const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));

let CASES = [];
let prevResult = null;

function vResistor(x, y1, y2, label, side = 'right') {
  const top = Math.min(y1, y2), bot = Math.max(y1, y2);
  const rTop = top + (bot - top) * 0.22, rH = (bot - top) * 0.56;
  const lx = side === 'left' ? x - 13 : x + 13;
  const anchor = side === 'left' ? 'end' : 'start';
  return `<line x1="${x}" y1="${top}" x2="${x}" y2="${rTop}" stroke="#395f75" stroke-width="2.2"/>
    <rect x="${x-9}" y="${rTop}" width="18" height="${rH}" fill="#fff" stroke="#395f75" stroke-width="2.2"/>
    <line x1="${x}" y1="${rTop+rH}" x2="${x}" y2="${bot}" stroke="#395f75" stroke-width="2.2"/>
    <text x="${lx}" y="${(top+bot)/2+4}" text-anchor="${anchor}" font-size="12" fill="#17344b">${esc(label)}</text>`;
}

function hResistor(x1, x2, y, label) {
  const left = Math.min(x1, x2), right = Math.max(x1, x2);
  const rL = left + (right - left) * 0.2, rW = (right - left) * 0.6;
  return `<line x1="${left}" y1="${y}" x2="${rL}" y2="${y}" stroke="#395f75" stroke-width="2.2"/>
    <rect x="${rL}" y="${y-9}" width="${rW}" height="18" fill="#fff" stroke="#395f75" stroke-width="2.2"/>
    <line x1="${rL+rW}" y1="${y}" x2="${right}" y2="${y}" stroke="#395f75" stroke-width="2.2"/>
    <text x="${(left+right)/2}" y="${y-15}" text-anchor="middle" font-size="11.5" fill="#17344b">${esc(label)}</text>`;
}

function deviceSymbol(device) {
  if (device === 'JFET') {
    return `<line x1="230" y1="100" x2="230" y2="190" stroke="#395f75" stroke-width="4.2"/>
      <line x1="130" y1="145" x2="230" y2="145" stroke="#395f75" stroke-width="2.2"/>
      <polygon points="211,138 229,145 211,152" fill="#395f75"/>
      <text x="248" y="150" font-size="12" font-weight="700" fill="#07766e">Q1 · JFET (N)</text>`;
  }
  const name = device === 'd-MOSFET' ? 'd-MOSFET (N)' : 'e-MOSFET (N)';
  return `<line x1="230" y1="100" x2="230" y2="124" stroke="#395f75" stroke-width="4"/>
    <line x1="230" y1="134" x2="230" y2="156" stroke="#395f75" stroke-width="4"/>
    <line x1="230" y1="166" x2="230" y2="190" stroke="#395f75" stroke-width="4"/>
    <line x1="205" y1="120" x2="205" y2="170" stroke="#395f75" stroke-width="3"/>
    <line x1="130" y1="145" x2="205" y2="145" stroke="#395f75" stroke-width="2.2"/>
    <polygon points="243,138 232,145 243,152" fill="#395f75"/>
    <text x="248" y="150" font-size="12" font-weight="700" fill="#07766e">Q1 · ${esc(name)}</text>`;
}

function drawSchematic(c, r) {
  // ใช้ค่าพารามิเตอร์ปัจจุบันจากผลคำนวณ ไม่ใช่ค่าตั้งต้นของกรณี
  const p = (r && r.inputs) ? r.inputs : c.params, bias = c.bias;
  const gateX = c.device === 'JFET' ? 230 : 205;
  let s = `<rect width="420" height="300" fill="#fbfdff"/>`;
  // VDD rail and GND
  s += `<line x1="55" y1="35" x2="340" y2="35" stroke="#395f75" stroke-width="2.2"/>
    <circle cx="230" cy="35" r="3.5" fill="#395f75"/>
    <text x="230" y="23" text-anchor="middle" font-size="13" font-weight="700" fill="#103658">+VDD = ${fmt(p.VDD, 1)} V</text>
    <line x1="100" y1="270" x2="300" y2="270" stroke="#395f75" stroke-width="2.2"/>
    <line x1="230" y1="270" x2="230" y2="278" stroke="#395f75" stroke-width="2"/>
    <line x1="218" y1="278" x2="242" y2="278" stroke="#395f75" stroke-width="2"/>
    <line x1="222" y1="283" x2="238" y2="283" stroke="#395f75" stroke-width="2"/>
    <line x1="226" y1="288" x2="234" y2="288" stroke="#395f75" stroke-width="2"/>
    <text x="258" y="288" font-size="11" fill="#486275">GND</text>`;
  // RD, RS — เชื่อม VDD rail ลง RD ให้ต่อเนื่องไม่มีช่องว่าง
  s += `<line x1="230" y1="35" x2="230" y2="47" stroke="#395f75" stroke-width="2.2"/>`;
  s += vResistor(230, 47, 100, `RD ${fmt(p.RD, 2)} kΩ`);
  s += `<circle cx="230" cy="100" r="3.5" fill="#395f75"/><text x="238" y="97" font-size="12" font-weight="700" fill="#17344b">D</text>`;
  s += `<circle cx="230" cy="190" r="3.5" fill="#395f75"/><text x="238" y="196" font-size="12" font-weight="700" fill="#17344b">S</text>`;
  if (p.RS > 0) {
    s += `<line x1="230" y1="190" x2="230" y2="200" stroke="#395f75" stroke-width="2.2"/>`;
    s += vResistor(230, 200, 258, `RS ${fmt(p.RS, 2)} kΩ`);
    s += `<line x1="230" y1="258" x2="230" y2="270" stroke="#395f75" stroke-width="2.2"/>`;
  } else {
    s += `<line x1="230" y1="190" x2="230" y2="270" stroke="#395f75" stroke-width="2.2"/>`;
  }
  // Bias network
  if (bias === 'Fixed Bias') {
    s += `<circle cx="130" cy="225" r="15" fill="#fff" stroke="#395f75" stroke-width="2"/>
      <text x="130" y="229" text-anchor="middle" font-size="11" font-weight="700" fill="#103658">VG</text>
      <line x1="130" y1="210" x2="130" y2="145" stroke="#395f75" stroke-width="2.2"/>
      <text x="112" y="250" font-size="11.5" fill="#17344b">${fmt(p.VG, 2)} V</text>`;
    s += `<line x1="130" y1="145" x2="${gateX}" y2="145" stroke="#395f75" stroke-width="2.2"/>`;
  } else if (bias === 'Self-Bias') {
    s += `<line x1="130" y1="145" x2="130" y2="160" stroke="#395f75" stroke-width="2.2"/>`;
    s += vResistor(130, 160, 258, `RG (IG≈0)`, 'left');
    s += `<line x1="130" y1="258" x2="130" y2="270" stroke="#395f75" stroke-width="2.2"/>
      <line x1="130" y1="145" x2="${gateX}" y2="145" stroke="#395f75" stroke-width="2.2"/>`;
  } else if (bias === 'Voltage-Divider Bias') {
    s += `<line x1="110" y1="35" x2="110" y2="47" stroke="#395f75" stroke-width="2.2"/>`;
    s += vResistor(110, 47, 122, `R1 ${fmt(p.R1, 0)} kΩ`, 'left');
    s += `<line x1="110" y1="122" x2="110" y2="145" stroke="#395f75" stroke-width="2.2"/>`;
    s += `<line x1="110" y1="145" x2="110" y2="168" stroke="#395f75" stroke-width="2.2"/>`;
    s += vResistor(110, 168, 258, `R2 ${fmt(p.R2, 0)} kΩ`, 'left');
    s += `<line x1="110" y1="258" x2="110" y2="270" stroke="#395f75" stroke-width="2.2"/>
      <circle cx="110" cy="145" r="3.5" fill="#395f75"/>
      <text x="110" y="136" text-anchor="middle" font-size="11" fill="#2a6396">VG</text>
      <line x1="110" y1="145" x2="${gateX}" y2="145" stroke="#395f75" stroke-width="2.2"/>`;
  } else if (bias === 'Drain Feedback Bias') {
    s += hResistor(145, 205, 100, `RG ${fmt(p.RG, 0)} kΩ`);
    s += `<line x1="205" y1="100" x2="230" y2="100" stroke="#395f75" stroke-width="2.2"/>
      <line x1="145" y1="100" x2="145" y2="145" stroke="#395f75" stroke-width="2.2"/>
      <line x1="145" y1="145" x2="${gateX}" y2="145" stroke="#395f75" stroke-width="2.2"/>
      <text x="70" y="148" font-size="11" fill="#a65a2c">Gate ← Drain</text>`;
  }
  s += deviceSymbol(c.device);
  if (r && r.status !== 'INVALID') {
    s += `<text x="18" y="149" font-size="11" fill="#07766e" font-weight="700">VG=${fmt(r.vg_v,2)}V</text>
      <text x="310" y="115" font-size="11" fill="#07766e" font-weight="700">VD=${fmt(r.vd_v,2)}V</text>
      <text x="300" y="210" font-size="11" fill="#07766e" font-weight="700">VS=${fmt(r.vs_v,2)}V</text>`;
  }
  $('schematic').innerHTML = s;
}

function axes(x0, x1, y0, y1, xMin, xMax, yMax, xLabel, yLabel, title) {
  let s = `<rect x="${x0}" y="${y0}" width="${x1-x0}" height="${y1-y0}" fill="#fff" stroke="#d7e4ec"/>
    <text x="${x0+6}" y="${y0-10}" font-size="13" font-weight="700" fill="#103658">${esc(title)}</text>
    <text x="${(x0+x1)/2}" y="${y1+30}" text-anchor="middle" font-size="12.5" font-weight="700" fill="#17344b">${esc(xLabel)}</text>
    <text x="${x0-42}" y="${(y0+y1)/2}" transform="rotate(-90 ${x0-42} ${(y0+y1)/2})" text-anchor="middle" font-size="12.5" font-weight="700" fill="#17344b">${esc(yLabel)}</text>`;
  for (let i = 0; i <= 5; i++) {
    const xv = xMin + (xMax - xMin) * i / 5;
    const px = x0 + (x1 - x0) * i / 5;
    s += `<line x1="${px}" y1="${y0}" x2="${px}" y2="${y1}" stroke="#e8f0f5"/>
      <text x="${px}" y="${y1+16}" text-anchor="middle" font-size="10.5" fill="#486275">${xv.toFixed(1)}</text>`;
    const yv = yMax * i / 5;
    const py = y1 - (y1 - y0) * i / 5;
    s += `<line x1="${x0}" y1="${py}" x2="${x1}" y2="${py}" stroke="#e8f0f5"/>
      <text x="${x0-7}" y="${py+4}" text-anchor="end" font-size="10.5" fill="#486275">${yv.toFixed(1)}</text>`;
  }
  return s;
}

function polyline(pts, mx, my, color, width = 2.8) {
  if (!pts || pts.length < 2) return '';
  const d = pts.map((p, i) => `${i ? 'L' : 'M'}${mx(p[0]).toFixed(2)} ${my(p[1]).toFixed(2)}`).join(' ');
  return `<path d="${d}" fill="none" stroke="${color}" stroke-width="${width}"/>`;
}

function qMarker(px, py, x0, y1, label, labelX) {
  return `<line x1="${px}" y1="${py}" x2="${px}" y2="${y1}" stroke="#a65a2c" stroke-dasharray="5 4" stroke-width="1.4"/>
    <line x1="${x0}" y1="${py}" x2="${px}" y2="${py}" stroke="#a65a2c" stroke-dasharray="5 4" stroke-width="1.4"/>
    <circle cx="${px}" cy="${py}" r="7" fill="#a65a2c" stroke="#fff" stroke-width="2.5"/>
    <text x="${labelX}" y="${py-12}" font-size="12.5" font-weight="700" fill="#814a22">${esc(label)}</text>`;
}

function drawTransferGraph(r) {
  const x0 = 62, x1 = 495, y0 = 38, y1 = 282;
  const tp = r.transfer_points || [], bp = r.bias_points || [];
  let xMin = Math.min(...tp.map(p => p[0]), ...bp.map(p => p[0]));
  let xMax = Math.max(...tp.map(p => p[0]), ...bp.map(p => p[0]));
  let yMax = Math.max(...tp.map(p => p[1]), ...bp.map(p => p[1]), r.idq_ma || 0, 1);
  if (!isFinite(xMin) || !isFinite(xMax) || xMax <= xMin) { xMin = -4; xMax = 0; }
  const pad = (xMax - xMin) * 0.05; xMin -= pad; xMax += pad; yMax *= 1.12;
  const mx = (v) => x0 + (v - xMin) / (xMax - xMin) * (x1 - x0);
  const my = (v) => y1 - v / yMax * (y1 - y0);
  let s = axes(x0, x1, y0, y1, xMin, xMax, yMax, 'VGS (V)', 'ID (mA)', 'A · Device Transfer × Circuit Bias Line');
  s += polyline(tp, mx, my, '#07766e');
  s += polyline(bp, mx, my, '#bd7332');
  if (r.q_transfer) {
    const [qx, qy] = r.q_transfer;
    const px = mx(qx), py = my(qy);
    s += qMarker(px, py, x0, y1, `Q (${qx.toFixed(2)} V, ${qy.toFixed(2)} mA)`, Math.min(px + 12, x1 - 150));
  } else {
    s += `<text x="${(x0+x1)/2}" y="${(y0+y1)/2}" text-anchor="middle" font-size="13" fill="#b53838">ไม่มี Q-point ที่ยืนยันได้</text>`;
  }
  s += `<text x="${x0+8}" y="${y0+16}" font-size="11" fill="#07766e">เขียว = Transfer</text>
    <text x="${x0+120}" y="${y0+16}" font-size="11" fill="#bd7332">ส้ม = Bias Line</text>`;
  $('graphTransfer').innerHTML = s;
}

function drawLoadGraph(r) {
  const x0 = 68, x1 = 710, y0 = 38, y1 = 260;
  if (!r.load_line) {
    $('graphLoad').innerHTML = `<rect width="760" height="320" fill="#fbfdff"/>
      <text x="380" y="160" text-anchor="middle" font-size="14" fill="#b53838">ไม่มี Drain Load Line สำหรับอินพุตที่ไม่ถูกต้อง</text>`;
    return;
  }
  const xMax = r.load_line.vds_max, yMax = r.load_line.id_max * 1.12;
  const mx = (v) => x0 + v / xMax * (x1 - x0);
  const my = (v) => y1 - v / yMax * (y1 - y0);
  let s = axes(x0, x1, y0, y1, 0, xMax, yMax, 'VDS (V)', 'ID (mA)', 'B · DC Drain Load Line + Q');
  s += polyline(r.load_line.points, mx, my, '#4a6c9f', 3);
  if (r.q_load) {
    const [qx, qy] = r.q_load;
    const px = mx(qx), py = my(qy);
    s += qMarker(px, py, x0, y1, `Q (${qx.toFixed(2)} V, ${qy.toFixed(2)} mA)`, Math.min(px + 12, x1 - 150));
  } else {
    s += `<text x="${(x0+x1)/2}" y="${(y0+y1)/2}" text-anchor="middle" font-size="13" fill="#b53838">ไม่มี Q-point ที่ยืนยันได้</text>`;
  }
  s += `<text x="${x0+10}" y="${y1-8}" font-size="11" fill="#4a6c9f">เส้นโหลด: ID = (VDD − VDS)/(RD + RS)</text>`;
  $('graphLoad').innerHTML = s;
}

function renderResult(c, r) {
  const b = $('statusBanner');
  b.className = 'banner ' + r.status;
  b.textContent = `${r.case} · ${r.device} · ${r.bias} → ${r.status} : ${r.message}`;
  const map = {r_idq:'idq_ma', r_vgsq:'vgsq_v', r_vdsq:'vdsq_v', r_vg:'vg_v', r_vs:'vs_v', r_vd:'vd_v', r_vdsat:'vdsat_v'};
  for (const [id, key] of Object.entries(map)) $(id).textContent = fmt(r[key]);
  $('equationBox').textContent = 'สมการที่ใช้: ' + r.equation;
  $('messageBox').textContent = r.message;

  if (prevResult && prevResult.case === r.case && prevResult.status === 'VALID' && r.status === 'VALID') {
    const d = (a, b) => { const v = a - b; return (v >= 0 ? '+' : '') + v.toFixed(3); };
    $('deltaBox').textContent = `เปรียบเทียบกับค่าก่อนหน้า (Input เดิมที่เปลี่ยน): ΔIDQ = ${d(r.idq_ma, prevResult.idq_ma)} mA · ΔVGSQ = ${d(r.vgsq_v, prevResult.vgsq_v)} V · ΔVDSQ = ${d(r.vdsq_v, prevResult.vdsq_v)} V`;
  } else {
    $('deltaBox').textContent = '';
  }
  drawSchematic(c, r);
  drawTransferGraph(r);
  drawLoadGraph(r);
  prevResult = r;
}

function renderParams(c) {
  $('deviceBadge').textContent = c.device;
  $('biasBadge').textContent = c.bias;
  const grid = $('paramGrid');
  grid.innerHTML = '';
  for (const [key, value] of Object.entries(c.params)) {
    const [label, unit] = c.labels[key] || [key, ''];
    const div = document.createElement('div');
    div.className = 'param';
    div.innerHTML = `<div class="lab"><span>${esc(label)}</span><span class="unit">${esc(unit)}</span></div>
      <input type="number" step="any" id="p_${key}" value="${value}" aria-label="${esc(label)}">`;
    grid.appendChild(div);
  }
  grid.querySelectorAll('input').forEach(inp => {
    inp.addEventListener('input', debounceAnalyze);
    inp.addEventListener('change', analyze);
  });
}

function collectParams(c) {
  const out = {};
  for (const key of Object.keys(c.params)) {
    const raw = $('p_' + key).value.trim();
    out[key] = raw === '' ? NaN : Number(raw);
  }
  return out;
}

let debounceTimer = null;
function debounceAnalyze() {
  clearTimeout(debounceTimer);
  debounceTimer = setTimeout(analyze, 220);
}

function currentCase() { return CASES.find(c => c.id === $('caseSelect').value); }

let requestSeq = 0;
async function analyze() {
  const c = currentCase();
  if (!c) return;
  const seq = ++requestSeq;
  try {
    const res = await fetch('/api/analyze', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({case: c.id, params: collectParams(c)}),
    });
    const data = await res.json();
    if (seq !== requestSeq) return; // ละทิ้งผลเก่าที่ตอบกลับช้ากว่า
    renderResult(c, data);
  } catch (err) {
    $('statusBanner').className = 'banner INVALID';
    $('statusBanner').textContent = 'ไม่สามารถติดต่อเซิร์ฟเวอร์ได้: ' + err.message;
  }
}

function selectCase(id) {
  $('caseSelect').value = id;
  prevResult = null;
  renderParams(currentCase());
  analyze();
}

async function init() {
  const res = await fetch('/api/cases');
  CASES = await res.json();
  const sel = $('caseSelect');
  sel.innerHTML = CASES.map(c => `<option value="${c.id}">${c.id} · ${esc(c.device)} · ${esc(c.bias)}</option>`).join('');
  sel.addEventListener('change', () => selectCase(sel.value));
  $('calcBtn').addEventListener('click', analyze);
  $('resetBtn').addEventListener('click', () => selectCase(sel.value));
  selectCase('EE02');
}

init();
