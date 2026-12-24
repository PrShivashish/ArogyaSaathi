// ===== THEME TOGGLE with crossfade =====
const root = document.documentElement;
const themeBtn = document.getElementById("themeBtn");
const lightLayer = document.querySelector(".hero-gradient--light");
const darkLayer  = document.querySelector(".hero-gradient--dark");

// smooth fade helper (optional: adds a brief class for global transitions)
function beginThemeFade(){
  document.body.classList.add("theme-fading");
  setTimeout(() => document.body.classList.remove("theme-fading"), 650);
}

(function initTheme(){
  try {
    const saved = localStorage.getItem("cs-theme");
    const initial = saved || "light";
    root.setAttribute("data-theme", initial);
    // set visible layer via CSS (opacity), just update button text here
    if (themeBtn) themeBtn.textContent = initial === "light" ? "🌙 Dark" : "☀️ Light";
  } catch(e){}
})();
if (themeBtn) {
  themeBtn.addEventListener("click", () => {
    const toDark = root.getAttribute("data-theme") !== "dark";
    beginThemeFade();
    root.setAttribute("data-theme", toDark ? "dark" : "light");
    try { localStorage.setItem("cs-theme", toDark ? "dark" : "light"); } catch(e){}
    themeBtn.textContent = toDark ? "☀️ Light" : "🌙 Dark";
  });
}

// ===== NAV =====
const navToggle = document.querySelector(".nav-toggle");
const navLinks = document.querySelector(".nav-links");
if (navToggle && navLinks) {
  function setMenu(open) {
    navToggle.setAttribute("aria-expanded", String(open));
    navToggle.setAttribute("aria-label", open ? "Close menu" : "Open menu");
    navLinks.classList.toggle("is-open", open);
  }
  navToggle.addEventListener("click", () => setMenu(!navLinks.classList.contains("is-open")));
  document.addEventListener("keydown", event => {
    if (event.key === "Escape" && navLinks.classList.contains("is-open")) {
      setMenu(false);
      navToggle.focus();
    }
  });
  navLinks.addEventListener("click", () => setMenu(false));
  matchMedia("(max-width: 1480px)").addEventListener("change", () => setMenu(false));
}

// Smooth scroll
document.querySelectorAll('.nav a[href^="#"], .foot-links a[href^="#"], .btn[href^="#"]').forEach(a => {
  a.addEventListener("click", e => {
    e.preventDefault();
    const id = a.getAttribute("href").slice(1);
    const el = document.getElementById(id);
    if (el) el.scrollIntoView({ behavior: "smooth" });
  });
});

// Footer year
const year = document.getElementById("year");
if (year) year.textContent = new Date().getFullYear();

// ===== FAQ ACCORDION =====
document.querySelectorAll(".accordion .item").forEach(item => {
  const trigger = item.querySelector(".trigger");
  if (!trigger) return;
  trigger.addEventListener("click", () => {
    const open = item.hasAttribute("open");
    document.querySelectorAll(".accordion .item").forEach(i => {
      i.removeAttribute("open");
      i.querySelector(".trigger")?.setAttribute("aria-expanded","false");
    });
    if (!open) {
      item.setAttribute("open", "");
      trigger.setAttribute("aria-expanded", "true");
    } else {
      trigger.setAttribute("aria-expanded", "false");
    }
  });
});

if (document.getElementById("heartForm")) {
const gaugeNeedle = document.getElementById("gaugeNeedle");
const gaugeLabel = document.getElementById("gaugeLabel");
function setGauge(prob) {
  const angle = -90 + (prob * 180); // [0..1] -> [-90..90]
  gaugeNeedle.style.setProperty("--angle", angle + "deg");
  gaugeLabel.textContent = "Model score: " + (prob * 100).toFixed(1) + "%";
}

// ===== FORM / PREDICTION + PROGRESS BAR =====
const form = document.getElementById("heartForm");
const resultDiv = document.getElementById("result");
const comparison = document.getElementById("comparison");
const resultText = document.getElementById("result-text");

const badgeThreshold = document.getElementById("badgeThreshold");
const analyzeBar = document.getElementById("analyzeBar");
const progressFill = document.getElementById("progressFill");
const progressText = document.getElementById("progressText");

badgeThreshold.textContent = "Awaiting model";

function toNum(id){ const v = document.getElementById(id).value.trim(); return v ? Number(v) : NaN; }
function toSel(id){ const v = document.getElementById(id).value.trim(); return v ? Number(v) : NaN; }

function collectInputList() {
  return [
    toNum("age"),
    toSel("sex"),
    toSel("cp"),
    toNum("trestbps"),
    toNum("chol"),
    toSel("fbs"),
    toSel("restecg"),
    toNum("thalachh"),
    toSel("exang"),
    toNum("oldpeak"),
    toSel("slope"),
    toNum("ca"),
    toSel("thal")
  ];
}

function startProgress() {
  analyzeBar.classList.remove("hidden");
  progressFill.style.width = "0%";
  progressText.textContent = "Analyzing…";
  let width = 0;
  const tick = () => {
    width += Math.max(0.8 - width, 0.02) * 0.2; // ease to ~80%
    if (width < 80) {
      progressFill.style.width = width.toFixed(2) + "%";
      requestAnimationFrame(tick);
    }
  };
  requestAnimationFrame(tick);
}

function finishProgress(success) {
  progressFill.style.width = "100%";
  progressText.textContent = success ? "Done" : "Error";
  setTimeout(() => { analyzeBar.classList.add("hidden"); }, 500);
}

function setResultUI(prediction, prob) {
  if (prediction === 1) {
    resultText.textContent = "Above model threshold. Educational demo only.";

    resultDiv.style.border = "1px solid rgba(239,68,68,.35)";
  } else {
    resultText.textContent = "At or below model threshold. Educational demo only.";

    resultDiv.style.border = "1px solid rgba(34,197,94,.35)";
  }
  setGauge(prob);
  resultDiv.classList.remove("hidden");
}

const examples = [[45,0,0,120,180,0,0,170,0,0,0,0,3], [52,1,2,135,210,0,1,155,0,1.2,1,1,2]];
const fields = ["age","sex","cp","trestbps","chol","fbs","restecg","thalachh","exang","oldpeak","slope","ca","thal"];
document.querySelectorAll("[data-case]").forEach(button => button.addEventListener("click", () => {
  const example = examples[Number(button.dataset.case)];
  fields.forEach((id,index) => {document.getElementById(id).value = String(example[index])});
  resultDiv.classList.add("hidden");
  form.querySelector("[type=submit]").focus({preventScroll:true});
}));
form.addEventListener("input", () => resultDiv.classList.add("hidden"));
form.addEventListener("submit", async function(e){
  e.preventDefault();

  if (!form.checkValidity()) {
    form.reportValidity();
    return;
  }

  resultText.textContent = "Analyzing…";
  comparison.textContent = "";

  resultDiv.classList.remove("hidden");
  setGauge(0);
  badgeThreshold.textContent = "Awaiting model";
  gaugeLabel.textContent = "Waiting for score";
  startProgress();

  const input_list = collectInputList();

  try {
    const data = window.scoreExample(input_list);
    if (!Number.isFinite(data.proba) || data.proba < 0 ||
        data.proba > 1 || ![0, 1].includes(data.prediction)) {
      throw new Error("Invalid model response");
    }
    if (!Number.isFinite(data.threshold)) throw new Error("Missing model threshold");
    badgeThreshold.textContent = "Threshold: " + data.threshold.toFixed(2);
    setResultUI(data.prediction, data.proba);
    const references = examples.map(values => window.scoreExample(values).proba);
    comparison.textContent = "Fixed examples for comparison: " +
      references.map((score, index) => (index ? "B" : "A") + " " + (score * 100).toFixed(1) + "%").join(" · ") +
      ". These scores describe model output, not your personal risk.";
    finishProgress(true);
    resultDiv.scrollIntoView({block:"nearest", behavior:"smooth"});
  } catch (err) {
    resultText.textContent = "The local model is unavailable. Reload this page and try a fictional example.";
    gaugeLabel.textContent = "Score unavailable";

    resultDiv.style.border = "1px solid rgba(245,158,11,.35)";
    finishProgress(false);
  }
});

document.getElementById("resetBtn").addEventListener("click", function(){
  resultDiv.classList.add("hidden");
  if (analyzeBar) analyzeBar.classList.add("hidden");
  setGauge(0);
});


}
