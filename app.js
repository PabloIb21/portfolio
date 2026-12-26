/* Pablo Ibarra — portfolio · interactions + EN/ES i18n */
(function () {
  "use strict";

  /* ---------- i18n dictionary ---------- */
  var I18N = {
    en: {
      title: "Pablo Ibarra — Software Developer",
      skip: "Skip to content",
      nav_about: "About", nav_stack: "Stack", nav_work: "Work",
      nav_xp: "XP", nav_contact: "Contact", nav_blog: "Blog",
      hero_tag: "Software Developer — 5+ yrs — Monterrey, MX",
      hero_sub: 'Software developer, <em>5+ years building quality, maintainable software</em> — end to end. Now going deep into AI.',
      hero_cta: "Hire me",
      hero_cta2: "See the work ↓",
      about_title: "About",
      about_p1: "I've spent <strong>more than five years</strong> turning product ideas into software people actually enjoy using. My core craft is the <strong>front end</strong> — component systems, performance, accessibility, the details that make a product feel finished.",
      about_p2: "Along the way I've worked close enough to the <strong>back end and mobile</strong> to ship features end to end. What pulls me now is <strong>artificial intelligence</strong>: building with <strong>LLMs, AI tooling and automation</strong>, aiming my next chapter where thoughtful interfaces meet intelligent systems.",
      about_quote: "\u201CThe best AI product is the one people barely notice they\u2019re using.\u201D",
      stack_title: "Stack",
      stack_core: "CORE STACK",
      stack_ai: "AI STACK",
      stack_ts: "Daily driver. Component libraries, services, tooling.",
      stack_react: "Years of production interfaces and design systems.",
      stack_python: "For AI, LLMs and automation — building intelligent features and workflows.",
      work_title: "Selected work",
      work_cfdi_disc: "AI · Grounded Q&A agent over Mexico's official CFDI/SAT docs",
      work_cfdi_desc: "A question-answering agent over the official CFDI/SAT invoicing docs: hybrid retrieval (Postgres + pgvector), a bounded tool loop with a mechanical citation validator, a 130-case labeled eval suite (answerable, unanswerable, adversarial) and an LLM-as-judge harness. Correctness 0.812, abstention 0.80, refusal rate 0.95 — measured, not claimed. Python backend, FastAPI, React/TS streaming chat.",
      work_mcp_disc: "AI · The agent's tools as an MCP server for external agents — measured",
      work_mcp_desc: "The same agent's tools exposed as an MCP server (TypeScript, stdio) that external agents like Claude Desktop or OpenCode can call — proxying the FastAPI backend so retrieval stays in one place. Measured with a 45-task tool-use eval: richer tool descriptions made the external agent fetch full passages before citing (0.756→0.889) and refuse honestly outside the corpus (2/5→5/5), at +34% tokens; a k=10 hint was tried and reverted — it traded citation discipline for headline completion. Zero fabricated citations across 135 runs. Includes a public playground: live tool calls, list-price cost per run and full-trace replay.",
      work_pulse_disc: "Mobile · Habit tracker, offline-first",
      work_pulse_desc: "Habit-tracking app in React Native with offline-first storage and playful, feedback-rich interactions.",
      xp_title: "Experience",
      xp_b1: "Developed and maintained scalable web applications in React, TypeScript, JavaScript, HTML and CSS — focused on performance, component reuse and solid architecture.",
      xp_b2: "Shipped new features and UI improvements centered on user experience, maintainability and performance.",
      xp_b3: "Integrated REST APIs and services to connect front end and back end.",
      xp_b4: "Ran code reviews and managed pull requests with Git and GitHub, keeping quality and consistency across the codebase.",
      xp_b5: "Built internal tools to automate processes and improve team productivity.",
      contact_title: "Let's build something.",
      contact_hint: "Open to remote and on-site roles in Monterrey, MX. Say hi.",
      menu: "Menu",
      bar_ts: "TypeScript: main language",
      bar_react: "React: production experience",
      bar_python: "Python: growing focus",
      ticker_tech: ["TypeScript", "React", "Python", "n8n", "AI & LLMs", "Front-end"],
      ticker_roles: ["Open to front-end roles", "Open to full stack roles", "Open to AI roles", "Remote & on-site · Monterrey"]
    },
    es: {
      title: "Pablo Ibarra — Desarrollador de Software",
      skip: "Saltar al contenido",
      nav_about: "Sobre mí", nav_stack: "Stack", nav_work: "Proyectos",
      nav_xp: "Experiencia", nav_contact: "Contacto", nav_blog: "Blog",
      hero_tag: "Software Developer — 5+ años — Monterrey, MX",
      hero_sub: 'Desarrollador de software con <em>más de 5 años creando software de calidad y fácil de mantener</em> — de punta a punta. Ahora, rumbo a la IA.',
      hero_cta: "Hablemos",
      hero_cta2: "Proyectos ↓",
      about_title: "Sobre mí",
      about_p1: "Llevo <strong>más de cinco años</strong> convirtiendo ideas de producto en software que la gente disfruta usar. Mi fuerte es el <strong>front end</strong>: sistemas de componentes, performance, accesibilidad y los detalles que hacen que un producto se sienta terminado.",
      about_p2: "Por el camino trabajé lo suficiente cerca del <strong>back end y mobile</strong> para lanzar features de punta a punta. Lo que más me mueve hoy es la <strong>inteligencia artificial</strong>: construir con <strong>LLMs, herramientas de IA y automatización</strong>, y apuntar mi siguiente paso a donde las interfaces bien hechas se cruzan con los sistemas inteligentes.",
      about_quote: "\u201CEl mejor producto de IA es el que ni siquiera notas que estás usando.\u201D",
      stack_title: "Stack",
      stack_core: "STACK PRINCIPAL",
      stack_ai: "STACK DE IA",
      stack_ts: "Mi lenguaje principal. Librerías de componentes, servicios y tooling.",
      stack_react: "Años de interfaces en producción y design systems.",
      stack_python: "Para IA, LLMs y automatización: features y flujos inteligentes.",
      work_title: "Proyectos destacados",
      work_cfdi_disc: "IA · Agente de Q&A con citas sobre la documentación oficial del SAT",
      work_cfdi_desc: "Agente de preguntas y respuestas sobre la documentación oficial del CFDI/SAT: retrieval híbrido (Postgres + pgvector), loop de herramientas acotado con validador mecánico de citas, suite de evaluación etiquetada de 130 casos (respondibles, no respondibles, adversariales) y juez LLM. Corrección 0.812, abstención 0.80, tasa de negativa 0.95 — medido, no prometido. Backend en Python, FastAPI y chat en streaming con React/TS.",
      work_mcp_disc: "IA · Los tools del agente como MCP server para agentes externos — medido",
      work_mcp_desc: "Los tools del mismo agente expuestos como MCP server (TypeScript, stdio) que agentes externos como Claude Desktop u OpenCode pueden consumir — proxeyando el backend FastAPI para que el retrieval viva en un solo lugar. Medido con un eval de tool-use de 45 tareas: las descriptions ricas hicieron que el agente externo lea los pasajes completos antes de citar (0.756→0.889) y rechace con honestidad lo que el corpus no responde (2/5→5/5), a +34% de tokens; un hint de k=10 se probó y se revirtió — cambiaba disciplina de citación por completion de titular. Cero citas fabricadas en 135 runs. Incluye un playground público con tool calls en vivo, costo a precio de lista por run y replay completo de trazas.",
      work_pulse_disc: "Mobile · App de hábitos, offline-first",
      work_pulse_desc: "App de hábitos en React Native: funciona sin conexión y tiene interacciones ágiles con muy buen feedback.",
      xp_title: "Experiencia",
      xp_b1: "Desarrollé y mantuve aplicaciones web escalables en React, TypeScript, JavaScript, HTML y CSS, con foco en performance, reutilización de componentes y una arquitectura sólida.",
      xp_b2: "Lancé features nuevas y mejoras de UI centradas en la experiencia de usuario, la mantenibilidad y el rendimiento.",
      xp_b3: "Integré APIs REST y servicios para conectar el front end con el back end.",
      xp_b4: "Hice code reviews y gestioné pull requests en Git y GitHub, cuidando la calidad y la consistencia de todo el codebase.",
      xp_b5: "Desarrollé herramientas internas para automatizar procesos y subir la productividad del equipo.",
      contact_title: "Hablemos.",
      contact_hint: "Abierto a roles remotos y presenciales en Monterrey, MX. Escríbeme.",
      menu: "Menú",
      bar_ts: "TypeScript: mi lenguaje principal",
      bar_react: "React: experiencia en producción",
      bar_python: "Python: enfocado en IA",
      ticker_tech: ["TypeScript", "React", "Python", "n8n", "IA & LLMs", "Front-end"],
      ticker_roles: ["Abierto a roles front-end", "Abierto a roles full stack", "Abierto a roles de IA", "Remoto y presencial · Monterrey"]
    }
  };

  var STORAGE_KEY = "pib-portfolio-lang";

  function buildTicker(el, items) {
    var html = "";
    for (var pass = 0; pass < 2; pass++) {
      for (var i = 0; i < items.length; i++) {
        html += "<span>" + items[i] + "</span><span class=\"star\">★</span>";
      }
    }
    el.innerHTML = html;
  }

  function setLang(lang) {
    var dict = I18N[lang] || I18N.en;
    document.documentElement.lang = lang;
    document.title = dict.title;

    document.querySelectorAll("[data-i18n]").forEach(function (el) {
      var key = el.getAttribute("data-i18n");
      if (key in dict) { el.textContent = dict[key]; }
    });
    document.querySelectorAll("[data-i18n-html]").forEach(function (el) {
      var key = el.getAttribute("data-i18n-html");
      if (key in dict) { el.innerHTML = dict[key]; }
    });
    document.querySelectorAll("[data-i18n-aria]").forEach(function (el) {
      var key = el.getAttribute("data-i18n-aria");
      if (key in dict) { el.setAttribute("aria-label", dict[key]); }
    });

    buildTicker(document.getElementById("tickerTech"), dict.ticker_tech);
    buildTicker(document.getElementById("tickerRoles"), dict.ticker_roles);

    var toggle = document.getElementById("langToggle");
    if (toggle) { toggle.textContent = lang === "es" ? "EN" : "ES"; }

    try { localStorage.setItem(STORAGE_KEY, lang); } catch (e) { /* private mode */ }
  }

  /* Initial language: saved choice, else browser language, else English */
  var initial = "en";
  try { initial = localStorage.getItem(STORAGE_KEY) || initial; } catch (e) { /* ignore */ }
  if (initial !== "en" && initial !== "es") {
    initial = (navigator.language || "en").toLowerCase().indexOf("es") === 0 ? "es" : "en";
  }
  setLang(initial);

  var toggleBtn = document.getElementById("langToggle");
  if (toggleBtn) {
    toggleBtn.addEventListener("click", function () {
      setLang(document.documentElement.lang === "es" ? "en" : "es");
    });
  }

  /* ---------- year ---------- */
  var yearEl = document.getElementById("year");
  if (yearEl) { yearEl.textContent = String(new Date().getFullYear()); }

  /* ---------- work accordion ---------- */
  document.querySelectorAll(".work-row").forEach(function (row) {
    row.addEventListener("click", function () {
      var open = row.getAttribute("aria-expanded") === "true";
      var detail = document.getElementById(row.getAttribute("aria-controls"));
      row.setAttribute("aria-expanded", String(!open));
      if (detail) { detail.hidden = open; }
    });
  });

  /* ---------- mobile menu ---------- */
  var topbar = document.querySelector(".topbar");
  var menuBtn = document.getElementById("menuToggle");
  if (topbar && menuBtn) {
    menuBtn.addEventListener("click", function () {
      var open = topbar.classList.toggle("menu-open");
      menuBtn.setAttribute("aria-expanded", String(open));
    });
    topbar.querySelectorAll("ul a").forEach(function (link) {
      link.addEventListener("click", function () {
        topbar.classList.remove("menu-open");
        menuBtn.setAttribute("aria-expanded", "false");
      });
    });
  }

  /* ---------- scroll reveals ---------- */
  var reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var items = document.querySelectorAll(".reveal");
  if (reduce || !("IntersectionObserver" in window)) {
    items.forEach(function (el) { el.classList.add("in"); });
    return;
  }
  var io = new IntersectionObserver(function (entries) {
    entries.forEach(function (e) {
      if (e.isIntersecting) { e.target.classList.add("in"); io.unobserve(e.target); }
    });
  }, { threshold: 0.1 });
  items.forEach(function (el) { io.observe(el); });
})();
