/* Aarambh — progressive enhancement only. The site is fully usable without this file. */
(function () {
  "use strict";

  /* Mobile navigation ---------------------------------------------------- */
  var toggle = document.querySelector(".nav-toggle");
  var nav = document.getElementById("site-nav");
  if (toggle && nav) {
    toggle.addEventListener("click", function () {
      var open = toggle.getAttribute("aria-expanded") === "true";
      toggle.setAttribute("aria-expanded", String(!open));
      nav.classList.toggle("is-open", !open);
    });
    nav.addEventListener("click", function (e) {
      if (e.target.closest("a")) {
        toggle.setAttribute("aria-expanded", "false");
        nav.classList.remove("is-open");
      }
    });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && toggle.getAttribute("aria-expanded") === "true") {
        toggle.setAttribute("aria-expanded", "false");
        nav.classList.remove("is-open");
        toggle.focus();
      }
    });
  }

  /* Reveal on intersection.
     Deliberately NOT scroll-position based: anchor jumps, restored scroll and
     keyboard paging must never land on invisible content. */
  var reveals = document.querySelectorAll(".reveal");
  var showAll = function () {
    Array.prototype.forEach.call(reveals, function (el) { el.classList.add("is-in"); });
  };
  if (reveals.length) {
    if (!("IntersectionObserver" in window) || document.visibilityState !== "visible") {
      /* No observer support, or the page was opened in a background tab (where
         IntersectionObserver never fires). The animation is decoration; showing
         the content is not optional. Skip straight to the visible state. */
      showAll();
    } else {
      var io = new IntersectionObserver(function (entries) {
        entries.forEach(function (entry) {
          if (entry.isIntersecting) {
            entry.target.classList.add("is-in");
            io.unobserve(entry.target);
          }
        });
      }, { rootMargin: "0px 0px -8% 0px", threshold: 0.05 });
      Array.prototype.forEach.call(reveals, function (el, i) {
        el.style.transitionDelay = (i % 4) * 60 + "ms";
        io.observe(el);
      });

      /* Safety net. IntersectionObserver callbacks do not run while the tab is
         hidden, so a page opened in a background tab and scrolled (session
         restore, cmd-click, "open in new tab") can end up with content stuck at
         opacity 0. Sweep anything already in the viewport on load, on scroll and
         whenever the tab becomes visible. Content must never be unreachable. */
      var sweep = function () {
        var stuck = document.querySelectorAll(".reveal:not(.is-in)");
        if (!stuck.length) {
          window.removeEventListener("scroll", onScroll);
          return;
        }
        Array.prototype.forEach.call(stuck, function (el) {
          var r = el.getBoundingClientRect();
          if (r.top < window.innerHeight && r.bottom > 0) el.classList.add("is-in");
        });
      };
      var ticking = false;
      var onScroll = function () {
        if (ticking) return;
        ticking = true;
        requestAnimationFrame(function () { ticking = false; sweep(); });
      };
      window.addEventListener("scroll", onScroll, { passive: true });
      window.addEventListener("resize", onScroll, { passive: true });
      window.addEventListener("load", function () { setTimeout(sweep, 300); });
      document.addEventListener("visibilitychange", function () {
        if (document.visibilityState === "visible") sweep();
      });
      /* Last resort: if anything is still hidden after 3s, the observer is not
         doing its job. Show everything rather than leave content unreachable. */
      setTimeout(showAll, 3000);
    }
  }

  /* Collection filter ---------------------------------------------------- */
  var filters = document.querySelector("[data-filters]");
  if (filters) {
    var cards = document.querySelectorAll("[data-category]");
    var count = document.querySelector("[data-count]");
    filters.addEventListener("click", function (e) {
      var btn = e.target.closest("button[data-filter]");
      if (!btn) return;
      var value = btn.getAttribute("data-filter");
      filters.querySelectorAll("button").forEach(function (b) {
        b.setAttribute("aria-pressed", String(b === btn));
      });
      var shown = 0;
      cards.forEach(function (card) {
        var match = value === "all" || card.getAttribute("data-category") === value;
        card.classList.toggle("is-hidden", !match);
        if (match) shown++;
      });
      if (count) count.textContent = shown + (shown === 1 ? " candle" : " candles");
      history.replaceState(null, "", value === "all" ? location.pathname : "?scent=" + value);
    });
    var preset = new URLSearchParams(location.search).get("scent");
    if (preset) {
      var target = filters.querySelector('button[data-filter="' + CSS.escape(preset) + '"]');
      if (target) target.click();
    }
  }

  /* Product gallery ------------------------------------------------------ */
  var thumbs = document.querySelector("[data-thumbs]");
  if (thumbs) {
    var mainImg = document.querySelector("[data-main-image]");
    thumbs.addEventListener("click", function (e) {
      var btn = e.target.closest("button");
      if (!btn || !mainImg) return;
      mainImg.src = btn.getAttribute("data-full");
      mainImg.srcset = "";
      mainImg.alt = btn.getAttribute("data-alt") || mainImg.alt;
      thumbs.querySelectorAll("button").forEach(function (b) {
        b.setAttribute("aria-current", String(b === btn));
      });
    });
  }

  /* Newsletter / contact forms — no backend wired yet, so hand off to email.
     Replace with a real endpoint before launch (see README). */
  document.querySelectorAll("form[data-handoff]").forEach(function (form) {
    var status = form.querySelector(".form-status");
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      var data = new FormData(form);
      var email = (data.get("email") || "").toString().trim();
      if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(email)) {
        if (status) { status.dataset.state = "error"; status.textContent = "Please enter a valid email address."; }
        return;
      }
      var subject = encodeURIComponent(form.getAttribute("data-subject") || "Website enquiry");
      var lines = [];
      data.forEach(function (v, k) { if (v) lines.push(k + ": " + v); });
      window.location.href = form.getAttribute("data-handoff") +
        "?subject=" + subject + "&body=" + encodeURIComponent(lines.join("\n"));
      if (status) { status.dataset.state = "ok"; status.textContent = "Opening your email app…"; }
    });
  });
})();
