// ===== CONFIG =====
const API_ENDPOINT = "http://127.0.0.1:5000/predict";
const DECISION_THRESHOLD = 0.40;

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
if (navToggle) {
  navToggle.addEventListener("click", () => {
    const expanded = navToggle.getAttribute("aria-expanded") === "true";
    navToggle.setAttribute("aria-expanded", String(!expanded));
    if (getComputedStyle(navLinks).display === "none") {
      navLinks.style.display = "flex";
      navLinks.style.flexDirection = "column";
      navLinks.style.position = "absolute";
      navLinks.style.right = "20px";
      navLinks.style.top = "66px";
      navLinks.style.background = getComputedStyle(document.body).getPropertyValue("--bg") || "#fff";
      navLinks.style.border = "1px solid var(--line)";
      navLinks.style.borderRadius = "12px";
      navLinks.style.padding = "12px";
      navLinks.style.gap = "10px";
      navLinks.style.boxShadow = "0 18px 40px rgba(2,6,23,.12)";
    } else {
      navLinks.style.display = "none";
    }
  });
}

// Smooth scroll
document.querySelectorAll('.nav a[href^="#"], .foot-links a[href^="#"], .btn[href^="#"]').forEach(a => {
  a.addEventListener("click", e => {
    e.preventDefault();
    const id = a.getAttribute("href").slice(1);
    const el = document.getElementById(id);
    if (el) el.scrollIntoView({ behavior: "smooth" });
    if (navLinks && getComputedStyle(navLinks).position === "absolute") navLinks.style.display = "none";
  });
});

// Footer year
document.getElementById("year").textContent = new Date().getFullYear();

// ===== FAQ ACCORDION =====
document.querySelectorAll(".accordion .item").forEach(item => {
  const trigger = item.querySelector(".trigger");
  trigger.addEventListener("click", () => {
    const open = item.hasAttribute("open");
    document.querySelectorAll(".accordion .item").forEach(i => i.removeAttribute("open"));
    if (!open) {
      item.setAttribute("open", "");
      trigger.setAttribute("aria-expanded", "true");
    } else {
      trigger.setAttribute("aria-expanded", "false");
    }
  });
});

// ===== GAUGE =====
const gaugeNeedle = document.getElementById("gaugeNeedle");
const gaugeLabel = document.getElementById("gaugeLabel");
function setGauge(prob) {
  const angle = -90 + (prob * 180); // [0..1] -> [-90..90]
  gaugeNeedle.style.setProperty("--angle", angle + "deg");
  gaugeLabel.textContent = "Estimated probability: " + (prob * 100).toFixed(1) + "%";
}

// ===== FORM / PREDICTION + PROGRESS BAR =====
const form = document.getElementById("heartForm");
const resultDiv = document.getElementById("result");
const resultText = document.getElementById("result-text");
const resultImg = document.getElementById("result-img");
const badgeThreshold = document.getElementById("badgeThreshold");
const analyzeBar = document.getElementById("analyzeBar");
const progressFill = document.getElementById("progressFill");
const progressText = document.getElementById("progressText");

badgeThreshold.textContent = "Threshold: " + DECISION_THRESHOLD.toFixed(2);

function toNum(id){ return Number(document.getElementById(id).value); }
function toSel(id){ return Number(document.getElementById(id).value); }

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
    Number(document.getElementById("oldpeak").value),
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
    resultText.textContent = "High estimated risk detected";
    resultImg.src = "https://images.unsplash.com/photo-1516542076529-1ea3854896e1?q=80&w=800&auto=format&fit=crop";
    resultDiv.style.border = "1px solid rgba(239,68,68,.35)";
  } else {
    resultText.textContent = "Low estimated risk";
    resultImg.src = "https://images.unsplash.com/photo-1494390248081-4e521a5940db?q=80&w=800&auto=format&fit=crop";
    resultDiv.style.border = "1px solid rgba(34,197,94,.35)";
  }
  setGauge(prob);
  resultDiv.classList.remove("hidden");
}

form.addEventListener("submit", async function(e){
  e.preventDefault();

  if (!form.checkValidity()) {
    form.reportValidity();
    return;
  }

  resultText.textContent = "Analyzing…";
  resultImg.src = "https://images.unsplash.com/photo-1582719478250-c89cae4dc85b?q=80&w=800&auto=format&fit=crop";
  resultDiv.classList.remove("hidden");
  setGauge(0);

  startProgress();

  const input_list = collectInputList();

  try {
    const res = await fetch(API_ENDPOINT, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ input_list: input_list })
    });

    const data = await res.json();
    const hasProba = typeof data.proba === "number";

    let prediction;
    if (data.prediction !== undefined) {
      prediction = Number(data.prediction);
    } else if (hasProba) {
      prediction = data.proba > DECISION_THRESHOLD ? 1 : 0;
    } else {
      prediction = 0;
    }

    let displayProb;
    if (hasProba) {
      displayProb = data.proba;
    } else if (prediction === 1) {
      displayProb = Math.max(DECISION_THRESHOLD + 0.05, 0.65);
    } else {
      displayProb = 0.25;
    }

    setResultUI(prediction, displayProb);
    finishProgress(true);
  } catch (err) {
    resultText.textContent = "Error connecting to prediction server.";
    resultImg.src = "https://images.unsplash.com/photo-1526256262350-7da7584cf5eb?q=80&w=800&auto=format&fit=crop";
    resultDiv.style.border = "1px solid rgba(245,158,11,.35)";
    finishProgress(false);
  }
});

document.getElementById("resetBtn").addEventListener("click", function(){
  resultDiv.classList.add("hidden");
  if (analyzeBar) analyzeBar.classList.add("hidden");
  setGauge(0);
});

