document.addEventListener("DOMContentLoaded", () => {
  // 1. Mobile Navigation Toggle
  const toggle = document.getElementById("navToggle");
  const navLinks = document.getElementById("navLinks");
  if (toggle && navLinks) {
    toggle.addEventListener("click", () => {
      const expanded = toggle.getAttribute("aria-expanded") === "true";
      toggle.setAttribute("aria-expanded", String(!expanded));
      navLinks.classList.toggle("open");
      toggle.textContent = expanded ? "☰" : "×";
    });
    navLinks.querySelectorAll("a").forEach((link) => {
      link.addEventListener("click", () => {
        navLinks.classList.remove("open");
        toggle.setAttribute("aria-expanded", "false");
        toggle.textContent = "☰";
      });
    });
  }

  // 1b. Mobile dropdown behavior
  document.querySelectorAll(".nav-dropdown-trigger").forEach((trigger) => {
    trigger.addEventListener("click", () => {
      const dropdown = trigger.closest(".nav-dropdown");
      if (!dropdown) return;
      const open = dropdown.classList.toggle("open");
      trigger.setAttribute("aria-expanded", String(open));
    });
  });

  // 2. Scroll-triggered Reveal Animations (respects prefers-reduced-motion)
  const reveals = document.querySelectorAll(".reveal");
  if ("IntersectionObserver" in window && reveals.length) {
    const observer = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            entry.target.classList.add("visible");
            observer.unobserve(entry.target);
          }
        });
      },
      { threshold: 0.12 }
    );
    reveals.forEach((el) => observer.observe(el));
  } else {
    reveals.forEach((el) => el.classList.add("visible"));
  }

  // 3. PWA Service Worker Registration
  if ("serviceWorker" in navigator) {
    navigator.serviceWorker.register("/sw.js").catch((err) => {
      console.warn("SW registration failed:", err);
    });
  }

  // 4. Web Push Notification Pre-Permission Modal & State Management
  const modal = document.getElementById("pushModal");
  const openBtn = document.getElementById("openPushSettings");
  const enableBtn = document.getElementById("enablePushBtn");
  const laterBtn = document.getElementById("laterPushBtn");
  const unsubBtn = document.getElementById("unsubscribePushBtn");
  const statusEl = document.getElementById("pushStatusText");

  const vapidPublicKey = document.body.dataset.vapidKey || "";

  function urlBase64ToUint8Array(base64String) {
    const padding = "=".repeat((4 - (base64String.length % 4)) % 4);
    const base64 = (base64String + padding).replace(/-/g, "+").replace(/_/g, "/");
    const rawData = window.atob(base64);
    return Uint8Array.from([...rawData].map((char) => char.charCodeAt(0)));
  }

  function isIOS() {
    return /iPad|iPhone|iPod/.test(navigator.userAgent) && !window.MSStream;
  }

  function isStandalone() {
    return window.matchMedia("(display-mode: standalone)").matches || window.navigator.standalone === true;
  }

  function updatePushUI() {
    if (!statusEl) return;
    if (!("Notification" in window) || !("PushManager" in window)) {
      statusEl.textContent = "Push notifications are not supported on this browser.";
      if (enableBtn) enableBtn.style.display = "none";
      return;
    }
    if (isIOS() && !isStandalone()) {
      statusEl.textContent = "On iPhone/iPad, tap Share → 'Add to Home Screen' first, then open the app to enable notifications.";
    } else if (Notification.permission === "granted") {
      statusEl.textContent = "Notifications are enabled for school notices and events.";
      if (enableBtn) enableBtn.style.display = "none";
      if (unsubBtn) unsubBtn.style.display = "inline-flex";
    } else if (Notification.permission === "denied") {
      statusEl.textContent = "Notifications are blocked in your browser settings. Please allow them to receive school alerts.";
      if (enableBtn) enableBtn.style.display = "none";
    } else {
      statusEl.textContent = "Receive instant alerts for exam schedules, holidays, and admission notices.";
      if (enableBtn) enableBtn.style.display = "inline-flex";
      if (unsubBtn) unsubBtn.style.display = "none";
    }
  }

  if (openBtn && modal) {
    openBtn.addEventListener("click", () => {
      updatePushUI();
      modal.classList.add("open");
    });
  }

  if (laterBtn && modal) {
    laterBtn.addEventListener("click", () => {
      localStorage.setItem("rosy_push_dismissed", "1");
      modal.classList.remove("open");
    });
  }

  if (enableBtn) {
    enableBtn.addEventListener("click", async () => {
      if (!("Notification" in window) || !vapidPublicKey) return;
      const permission = await Notification.requestPermission();
      if (permission === "granted") {
        const reg = await navigator.serviceWorker.ready;
        const sub = await reg.pushManager.subscribe({
          userVisibleOnly: true,
          applicationServerKey: urlBase64ToUint8Array(vapidPublicKey),
        });
        await fetch("/api/push/subscribe/", {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            "X-CSRFToken": document.body.dataset.csrf || "",
          },
          body: JSON.stringify(sub.toJSON()),
        });
      }
      updatePushUI();
    });
  }

  if (unsubBtn) {
    unsubBtn.addEventListener("click", async () => {
      const reg = await navigator.serviceWorker.ready;
      const sub = await reg.pushManager.getSubscription();
      if (sub) {
        await fetch("/api/push/unsubscribe/", {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            "X-CSRFToken": document.body.dataset.csrf || "",
          },
          body: JSON.stringify({ endpoint: sub.endpoint }),
        });
        await sub.unsubscribe();
      }
      updatePushUI();
    });
  }
});

// 5. Client-side Category Filter Pills
document.addEventListener("DOMContentLoaded", () => {
  document.querySelectorAll("[data-filter-group]").forEach((group) => {
    const targetSelector = group.dataset.filterGroup;
    const items = document.querySelectorAll(targetSelector);
    group.querySelectorAll("[data-filter]").forEach((btn) => {
      btn.addEventListener("click", () => {
        group.querySelectorAll("[data-filter]").forEach((b) => b.classList.remove("active"));
        btn.classList.add("active");
        const val = btn.dataset.filter;
        items.forEach((item) => {
          item.style.display = val === "all" || item.dataset.category === val ? "" : "none";
        });
      });
    });
  });

  // 6. Gallery Lightbox
  const lb = document.getElementById("lightboxModal");
  const lbImg = document.getElementById("lightboxImg");
  const lbClose = document.getElementById("lightboxClose");
  if (lb && lbImg) {
    document.querySelectorAll("[data-lightbox]").forEach((el) => {
      el.addEventListener("click", (e) => {
        e.preventDefault();
        lbImg.src = el.dataset.lightbox;
        lbImg.alt = el.dataset.caption || "Gallery image";
        lb.classList.add("open");
      });
    });
    if (lbClose) lbClose.addEventListener("click", () => lb.classList.remove("open"));
    lb.addEventListener("click", (e) => { if (e.target === lb) lb.classList.remove("open"); });
  }

  // 7. Back to Top Button
  const topBtn = document.getElementById("backToTop");
  if (topBtn) {
    window.addEventListener("scroll", () => {
      topBtn.classList.toggle("visible", window.scrollY > 400);
    }, { passive: true });
    topBtn.addEventListener("click", () => window.scrollTo({ top: 0, behavior: "smooth" }));
  }

  // 8. Enhanced Scroll Reveals (.reveal-left, .reveal-right, .reveal-scale)
  const extraReveals = document.querySelectorAll(".reveal-left, .reveal-right, .reveal-scale");
  if ("IntersectionObserver" in window && extraReveals.length) {
    const extraObserver = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            entry.target.classList.add("visible");
            extraObserver.unobserve(entry.target);
          }
        });
      },
      { threshold: 0.1 }
    );
    extraReveals.forEach((el) => extraObserver.observe(el));
  } else {
    extraReveals.forEach((el) => el.classList.add("visible"));
  }

  // 6. Animated Statistic Counters
  const counters = document.querySelectorAll("[data-count-target]");
  if ("IntersectionObserver" in window && counters.length) {
    const counterObserver = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (!entry.isIntersecting) return;
          const el = entry.target;
          const raw = el.getAttribute("data-count-target") || "";
          const match = raw.match(/^(\d+)(.*)$/);
          if (match) {
            const target = parseInt(match[1], 10);
            const suffix = match[2] || "";
            const duration = 1100;
            const start = performance.now();
            const step = (now) => {
              const progress = Math.min((now - start) / duration, 1);
              const eased = 1 - Math.pow(1 - progress, 3);
              el.textContent = Math.floor(eased * target) + suffix;
              if (progress < 1) requestAnimationFrame(step);
              else el.textContent = raw;
            };
            requestAnimationFrame(step);
          }
          counterObserver.unobserve(el);
        });
      },
      { threshold: 0.3 }
    );
    counters.forEach((el) => counterObserver.observe(el));
  }

  // 7. FAQ Accordion
  document.querySelectorAll(".faq-question").forEach((btn) => {
    btn.addEventListener("click", () => {
      const item = btn.closest(".faq-item");
      if (!item) return;
      const isOpen = item.classList.contains("open");
      item.classList.toggle("open", !isOpen);
      btn.setAttribute("aria-expanded", String(!isOpen));
    });
  });
});

// PWA Install Button (Android, Desktop Chrome/Edge, and iOS Safari)
(function () {
  let deferredPrompt = null;
  const installBtn = document.getElementById("installAppBtn");
  if (!installBtn) return;

  const isStandalone = window.matchMedia("(display-mode: standalone)").matches || window.navigator.standalone === true;
  if (isStandalone) {
    installBtn.style.display = "none";
    return;
  }

  window.addEventListener("beforeinstallprompt", (e) => {
    e.preventDefault();
    deferredPrompt = e;
    installBtn.style.display = "inline-flex";
  });

  installBtn.addEventListener("click", async () => {
    if (deferredPrompt) {
      deferredPrompt.prompt();
      await deferredPrompt.userChoice;
      deferredPrompt = null;
      return;
    }
    const isIOS = /iPad|iPhone|iPod/.test(navigator.userAgent) && !window.MSStream;
    if (isIOS) {
      alert("To install on iPhone/iPad: tap the Share button in Safari, then choose 'Add to Home Screen'.");
    } else {
      alert("To install this app: open your browser menu and select 'Install App' or 'Add to Home Screen'.");
    }
  });
})();
