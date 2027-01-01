document.documentElement.classList.add("js");

document.addEventListener("DOMContentLoaded", () => {
  // 1. Mobile Navigation Toggle
  const toggle = document.getElementById("navToggle");
  const navLinks = document.getElementById("navLinks");
  if (toggle && navLinks) {
    const backdrop = document.getElementById("navBackdrop");
    const closeNav = () => {
      navLinks.classList.remove("open");
      toggle.setAttribute("aria-expanded", "false");
      toggle.textContent = "☰";
      if (backdrop) {
        backdrop.classList.remove("visible");
        backdrop.setAttribute("aria-hidden", "true");
      }
      navLinks.querySelectorAll(".nav-dropdown").forEach((dropdown) => {
        dropdown.classList.remove("open");
        dropdown.querySelector(".nav-dropdown-trigger")?.setAttribute("aria-expanded", "false");
      });
    };

    toggle.addEventListener("click", () => {
      const expanded = toggle.getAttribute("aria-expanded") === "true";
      if (expanded) {
        closeNav();
      } else {
        toggle.setAttribute("aria-expanded", "true");
        navLinks.classList.add("open");
        toggle.textContent = "×";
        if (backdrop) {
          backdrop.classList.add("visible");
          backdrop.setAttribute("aria-hidden", "false");
        }
      }
    });
    if (backdrop) backdrop.addEventListener("click", closeNav);
    navLinks.querySelectorAll("a").forEach((link) => {
      link.addEventListener("click", closeNav);
    });
    document.addEventListener("click", (event) => {
      if (navLinks.classList.contains("open") && !navLinks.contains(event.target) && !toggle.contains(event.target)) {
        closeNav();
      }
    });
    document.addEventListener("keydown", (event) => {
      if (event.key === "Escape" && navLinks.classList.contains("open")) {
        closeNav();
        toggle.focus();
      }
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
    navigator.serviceWorker.register("/sw.js", { scope: "/" }).catch((err) => {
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

  async function allowAllNotifications(btn) {
    if (!("Notification" in window)) {
      if (statusEl) statusEl.textContent = "Notifications are not supported on this browser.";
      return;
    }
    const origText = btn ? btn.textContent : "";
    if (btn) {
      btn.disabled = true;
      btn.textContent = "Allowing...";
    }
    try {
      const permission = Notification.permission === "granted"
        ? "granted"
        : await Notification.requestPermission();

      if (permission === "granted") {
        try { localStorage.setItem("rosy_notif_allowed", "1"); } catch (e) {}
        try {
          new Notification("Rosy Exclusive Secondary School", {
            body: "All school notifications are now allowed!",
            icon: "/static/icons/icon-192x192.png",
          });
        } catch (notifErr) {
          console.warn("Confirmation notification skipped:", notifErr);
        }
        if ("serviceWorker" in navigator) {
          navigator.serviceWorker.ready
            .then(async (reg) => {
              if (typeof reg.showNotification === "function") {
                reg.showNotification("Rosy Exclusive Secondary School", {
                  body: "All school notifications are now allowed!",
                  icon: "/static/icons/icon-192x192.png",
                  badge: "/static/icons/icon-192x192.png",
                  vibrate: [200, 100, 200],
                }).catch(() => {});
              }
              if (vapidPublicKey && "PushManager" in window) {
                let sub = await reg.pushManager.getSubscription();
                if (!sub) {
                  sub = await reg.pushManager.subscribe({
                    userVisibleOnly: true,
                    applicationServerKey: urlBase64ToUint8Array(vapidPublicKey),
                  });
                }
                await fetch("/api/push/subscribe/", {
                  method: "POST",
                  headers: {
                    "Content-Type": "application/json",
                    "X-CSRFToken": document.body.dataset.csrf || "",
                  },
                  body: JSON.stringify(sub.toJSON()),
                }).catch(() => {});
              }
            })
            .catch((subErr) => console.warn("Push subscription skipped:", subErr));
        }
        if (statusEl) statusEl.textContent = "All school notifications are allowed!";
        if (btn) btn.textContent = "Allowed ✓";
        setTimeout(() => {
          if (modal) modal.classList.remove("open");
          if (btn) {
            btn.disabled = false;
            btn.textContent = origText;
          }
        }, 800);
        return;
      }

      if (permission === "denied") {
        if (statusEl) {
          statusEl.textContent = "Notifications are blocked in your browser settings. Please allow them from the site settings icon in the address bar.";
        }
      }
    } catch (err) {
      console.error("Allow notifications failed:", err);
      if (statusEl) statusEl.textContent = "Could not enable notifications. Please try again.";
    }
    if (btn) {
      btn.disabled = false;
      btn.textContent = origText;
    }
    updatePushUI();
  }

  if (enableBtn) {
    enableBtn.addEventListener("click", () => allowAllNotifications(enableBtn));
  }

  if (unsubBtn) {
    unsubBtn.addEventListener("click", () => allowAllNotifications(unsubBtn));
  }

  const navEnableNotifBtn = document.getElementById("navEnableNotifBtn");
  if (navEnableNotifBtn) {
    navEnableNotifBtn.addEventListener("click", () => {
      const navList = document.getElementById("navLinks") || document.querySelector(".nav-links");
      navList?.classList.remove("open");
      if (isIOS() && !isStandalone()) {
        updatePushUI();
        modal?.classList.add("open");
        return;
      }
      allowAllNotifications(navEnableNotifBtn);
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
      const answer = document.getElementById(btn.getAttribute("aria-controls"));
      if (answer) answer.setAttribute("aria-hidden", String(isOpen));
      const icon = btn.querySelector(".faq-icon");
      if (icon) icon.textContent = isOpen ? "+" : "−";
    });
  });

  document.querySelectorAll("[data-auto-slider]").forEach((carousel) => {
    const track = carousel.querySelector(".auto-carousel-track");
    const slides = [...carousel.querySelectorAll("[data-slider-slide]")];
    const dots = [...carousel.querySelectorAll("[data-slider-go]")];
    const controls = carousel.querySelector("[data-slider-controls]");
    const pauseButton = carousel.querySelector("[data-slider-pause]");
    const uninterrupted = carousel.hasAttribute("data-slider-uninterrupted");
    if (!track || !slides.length) return;

    const motionPreference = window.matchMedia("(prefers-reduced-motion: reduce)");
    let reducedMotion = motionPreference.matches;
    let isVisible = false;
    let activeIndex = 0;
    let rotationTimer = null;
    let rotationPaused = false;
    let wrappingForward = false;
    const wrapSlide = slides.length > 1 ? slides[0].cloneNode(true) : null;

    if (wrapSlide) {
      wrapSlide.removeAttribute("id");
      wrapSlide.querySelectorAll("[id]").forEach((element) => element.removeAttribute("id"));
      wrapSlide.setAttribute("data-slider-clone", "");
      wrapSlide.setAttribute("aria-hidden", "true");
      wrapSlide.setAttribute("inert", "");
      track.append(wrapSlide);
    }

    const updateSlideAccessibility = (cloneIsActive = false) => {
      slides.forEach((slide, slideIndex) => {
        const inactive = cloneIsActive || slideIndex !== activeIndex;
        slide.setAttribute("aria-hidden", String(inactive));
        slide.toggleAttribute("inert", inactive);
      });
      if (wrapSlide) {
        wrapSlide.setAttribute("aria-hidden", String(!cloneIsActive));
        wrapSlide.toggleAttribute("inert", !cloneIsActive);
      }
      dots.forEach((dot, dotIndex) => {
        dot.setAttribute("aria-pressed", String(dotIndex === activeIndex));
      });
    };

    const finishForwardWrap = () => {
      if (!wrappingForward) return;
      track.style.transition = "none";
      track.style.transform = "translateX(0%)";
      wrappingForward = false;
      updateSlideAccessibility();
      void track.offsetWidth;
      track.style.removeProperty("transition");
    };

    const showSlide = (index) => {
      activeIndex = (index + slides.length) % slides.length;
      track.style.transform = `translateX(-${activeIndex * 100}%)`;
      updateSlideAccessibility();
    };

    const advanceSlide = () => {
      if (activeIndex === slides.length - 1 && wrapSlide && !reducedMotion) {
        activeIndex = 0;
        wrappingForward = true;
        track.style.transform = `translateX(-${slides.length * 100}%)`;
        updateSlideAccessibility(true);
        return;
      }
      showSlide(activeIndex + 1);
    };

    const stopRotation = () => {
      window.clearInterval(rotationTimer);
      rotationTimer = null;
    };

    const startRotation = () => {
      if (
        reducedMotion ||
        rotationPaused ||
        rotationTimer ||
        slides.length < 2 ||
        document.hidden ||
        !isVisible ||
        (!uninterrupted && (carousel.matches(":hover") || carousel.contains(document.activeElement)))
      ) return;
      rotationTimer = window.setInterval(advanceSlide, Number(carousel.dataset.sliderInterval) || 5500);
    };

    const moveTo = (index) => {
      finishForwardWrap();
      showSlide(index);
      stopRotation();
      startRotation();
    };

    showSlide(activeIndex);
    track.addEventListener("transitionend", (event) => {
      if (event.target === track && event.propertyName === "transform") {
        finishForwardWrap();
      }
    });
    if (controls && slides.length < 2) controls.hidden = true;
    carousel.querySelector("[data-slider-previous]")?.addEventListener("click", () => moveTo(activeIndex - 1));
    carousel.querySelector("[data-slider-next]")?.addEventListener("click", () => {
      finishForwardWrap();
      advanceSlide();
      stopRotation();
      startRotation();
    });
    dots.forEach((dot) => {
      dot.addEventListener("click", () => moveTo(Number(dot.dataset.sliderGo)));
    });

    if (pauseButton) {
      pauseButton.hidden = reducedMotion;
      pauseButton.addEventListener("click", () => {
        rotationPaused = !rotationPaused;
        pauseButton.setAttribute("aria-pressed", String(rotationPaused));
        pauseButton.setAttribute("aria-label", rotationPaused ? "Resume automatic rotation" : "Pause automatic rotation");
        pauseButton.textContent = rotationPaused ? "Play" : "Pause";
        if (rotationPaused) stopRotation();
        else startRotation();
      });
    }

    if (!uninterrupted) {
      carousel.addEventListener("pointerenter", stopRotation);
      carousel.addEventListener("pointerleave", startRotation);
      carousel.addEventListener("focusin", stopRotation);
      carousel.addEventListener("focusout", (event) => {
        if (!carousel.contains(event.relatedTarget) && !carousel.matches(":hover")) {
          startRotation();
        }
      });
    }
    document.addEventListener("visibilitychange", () => {
      if (document.hidden) stopRotation();
      else startRotation();
    });
    motionPreference.addEventListener("change", (event) => {
      reducedMotion = event.matches;
      if (pauseButton) pauseButton.hidden = reducedMotion;
      if (reducedMotion) stopRotation();
      else startRotation();
    });
    if ("IntersectionObserver" in window) {
      const visibilityObserver = new IntersectionObserver((entries) => {
        isVisible = entries.some((entry) => entry.isIntersecting);
        if (isVisible) startRotation();
        else stopRotation();
      }, { threshold: 0.25 });
      visibilityObserver.observe(carousel);
    } else {
      isVisible = true;
    }
    startRotation();
  });
});

// PWA installation (native prompt where available, platform guidance otherwise)
(function () {
  let deferredPrompt = null;
  const installBtn = document.getElementById("installAppBtn");
  if (!installBtn) return;

  const installItem = installBtn.closest(".nav-install-item");
  const helpDialog = document.getElementById("installHelpDialog");
  const helpText = document.getElementById("installHelpText");
  const closeHelp = document.getElementById("closeInstallHelp");
  const isStandalone = () => window.matchMedia("(display-mode: standalone)").matches || window.navigator.standalone === true;
  const isAppleTouchDevice = () =>
    /iPhone|iPad|iPod/.test(navigator.userAgent) ||
    (navigator.platform === "MacIntel" && navigator.maxTouchPoints > 1);
  const setInstallVisibility = (installed) => {
    if (installItem) installItem.hidden = installed;
    else installBtn.hidden = installed;
  };
  const showInstallHelp = (message) => {
    if (!helpDialog || !helpText || typeof helpDialog.showModal !== "function") {
      window.alert(message);
      return;
    }
    helpText.textContent = message;
    if (!helpDialog.open) helpDialog.showModal();
  };

  const INSTALLED_KEY = "rosy_app_installed";
  const isAppInstalled = () => isStandalone() || localStorage.getItem(INSTALLED_KEY) === "1";

  setInstallVisibility(isAppInstalled());
  closeHelp?.addEventListener("click", () => helpDialog?.close());
  helpDialog?.addEventListener("close", () => installBtn.focus());

  window.addEventListener("beforeinstallprompt", (e) => {
    e.preventDefault();
    deferredPrompt = e;
    window.__rosyDeferredPrompt = e;
  });

  window.addEventListener("appinstalled", () => {
    deferredPrompt = null;
    window.__rosyDeferredPrompt = null;
    localStorage.setItem(INSTALLED_KEY, "1");
    setInstallVisibility(true);
  });

  installBtn.addEventListener("click", async () => {
    const promptEvent = deferredPrompt || window.__rosyDeferredPrompt;
    if (promptEvent) {
      deferredPrompt = null;
      window.__rosyDeferredPrompt = null;
      try {
        await promptEvent.prompt();
        const choice = await promptEvent.userChoice;
        if (choice.outcome === "accepted") {
          localStorage.setItem(INSTALLED_KEY, "1");
          setInstallVisibility(true);
        }
      } catch (error) {
        console.error("The PWA installation prompt could not be opened:", error);
      }
      return;
    }
    if (isAppleTouchDevice()) {
      showInstallHelp("In Safari, tap Share (⎋), choose Add to Home Screen, then tap Add.");
    } else {
      showInstallHelp("To install this app, open your browser menu (⋮) and select 'Install app' or 'Add to Home Screen'.");
    }
  });
})();


/* Auto-prompt Notifications & Install App Suggestion Banner (2-minute Later cooldown) */
(() => {
  const isStandalone = () =>
    window.matchMedia("(display-mode: standalone)").matches || window.navigator.standalone === true;

  // 1. Prompt for Notifications immediately on open, and auto-subscribe to Web Push when granted
  const ensurePushSubscribed = async () => {
    try {
      if (!("serviceWorker" in navigator) || !("PushManager" in window)) return;
      const vapidKey = document.body?.dataset?.vapidKey;
      const csrf = document.body?.dataset?.csrf;
      if (!vapidKey) return;
      const reg = await navigator.serviceWorker.ready;
      let sub = await reg.pushManager.getSubscription();
      if (!sub) {
        const padding = "=".repeat((4 - (vapidKey.length % 4)) % 4);
        const base64 = (vapidKey + padding).replace(/-/g, "+").replace(/_/g, "/");
        const raw = atob(base64);
        const keyBytes = Uint8Array.from([...raw].map((c) => c.charCodeAt(0)));
        sub = await reg.pushManager.subscribe({ userVisibleOnly: true, applicationServerKey: keyBytes });
      }
      await fetch("/api/push/subscribe/", {
        method: "POST",
        headers: { "Content-Type": "application/json", "X-CSRFToken": csrf || "" },
        body: JSON.stringify(sub.toJSON()),
      });
    } catch (err) {
      console.warn("Auto push subscribe skipped:", err);
    }
  };

  const NOTIF_ALLOWED_KEY = "rosy_notif_allowed";
  const requestNotif = () => {
    if (!("Notification" in window)) return;
    if (Notification.permission === "granted") {
      try { localStorage.setItem(NOTIF_ALLOWED_KEY, "1"); } catch (e) {}
      ensurePushSubscribed();
      return;
    }
    try {
      if (localStorage.getItem(NOTIF_ALLOWED_KEY) === "1") return;
    } catch (e) {}
    if (Notification.permission === "default") {
      // Show a clean tap-to-allow bar so mobile browsers (Android/iOS) allow requestPermission() on click
      if (document.getElementById("rosyNotifPrompt")) return;
      const bar = document.createElement("div");
      bar.id = "rosyNotifPrompt";
      bar.style.cssText = [
        "position: fixed",
        "top: 0.75rem",
        "left: 1rem",
        "right: 1rem",
        "margin: 0 auto",
        "max-width: 380px",
        "z-index: 10000",
        "background: #1e1b4b",
        "color: #ffffff",
        "padding: 0.85rem 1rem",
        "border-radius: 0.85rem",
        "box-shadow: 0 10px 25px rgba(15, 23, 42, 0.35)",
        "display: flex",
        "align-items: center",
        "justify-content: space-between",
        "gap: 0.75rem",
        "font-family: inherit",
      ].join(";");
      bar.innerHTML = `
        <div style="font-size: 0.84rem; line-height: 1.35;"><strong>School Alerts:</strong> Get instant notice notifications.</div>
        <div style="display: flex; gap: 0.4rem; flex-shrink: 0;">
          <button type="button" id="rosyNotifBlockBtn" style="padding: 0.4rem 0.65rem; border-radius: 0.45rem; border: 1px solid rgba(255,255,255,0.25); background: transparent; color: #e2e8f0; font-size: 0.78rem; cursor: pointer;">Later</button>
          <button type="button" id="rosyNotifAllowBtn" style="padding: 0.4rem 0.8rem; border-radius: 0.45rem; border: none; background: #4f46e5; color: #ffffff; font-size: 0.78rem; font-weight: 600; cursor: pointer;">Allow</button>
        </div>
      `;
      document.body.appendChild(bar);
      document.getElementById("rosyNotifAllowBtn")?.addEventListener("click", () => {
        bar.remove();
        Notification.requestPermission()
          .then((perm) => {
            if (perm === "granted") {
              try { localStorage.setItem(NOTIF_ALLOWED_KEY, "1"); } catch (e) {}
              ensurePushSubscribed();
            }
          })
          .catch(() => {});
      });
      document.getElementById("rosyNotifBlockBtn")?.addEventListener("click", () => {
        bar.remove();
      });
    }
  };
  requestNotif();

  // 2. Install App Suggestion Banner with "Install" and "Later" (2 min cooldown, mobile only)
  const isMobileDevice = () => /Android|iPhone|iPad|iPod|Mobile/i.test(navigator.userAgent);
  const INSTALLED_KEY = "rosy_app_installed";
  const isInstalled = () => isStandalone() || localStorage.getItem(INSTALLED_KEY) === "1";
  if (!isMobileDevice() || isInstalled()) return;

  const LATER_KEY = "rosy_install_later_at";
  const COOLDOWN_MS = 2 * 60 * 1000;

  const banner = document.createElement("div");
  banner.id = "rosyInstallBanner";
  banner.style.cssText = [
    "position: fixed",
    "bottom: 1rem",
    "right: 1rem",
    "left: 1rem",
    "margin: 0 auto",
    "z-index: 9999",
    "max-width: 360px",
    "background: #0f172a",
    "color: #ffffff",
    "padding: 1rem 1.15rem",
    "border-radius: 0.85rem",
    "box-shadow: 0 12px 30px rgba(15, 23, 42, 0.35)",
    "display: none",
    "flex-direction: column",
    "gap: 0.75rem",
    "font-family: inherit",
  ].join(";");

  banner.innerHTML = `
    <div style="font-weight: 700; font-size: 0.95rem;">Install Rosy Exclusive English Boarding School App</div>
    <div id="rosyInstallMsg" style="font-size: 0.82rem; color: #cbd5e1;">Get quick access to notices, exam results, and school updates.</div>
    <div style="display: flex; gap: 0.5rem; justify-content: flex-end;">
      <button type="button" id="rosyLaterBtn" style="padding: 0.45rem 0.85rem; border-radius: 0.5rem; border: 1px solid #475569; background: transparent; color: #e2e8f0; cursor: pointer; font-size: 0.82rem; font-weight: 600;">Later</button>
      <button type="button" id="rosyInstallNowBtn" style="padding: 0.45rem 0.95rem; border-radius: 0.5rem; border: none; background: #4f46e5; color: #ffffff; cursor: pointer; font-size: 0.82rem; font-weight: 600;">Install</button>
    </div>
  `;
  document.body.appendChild(banner);

  const showBanner = () => {
    if (!isInstalled()) banner.style.display = "flex";
  };

  const scheduleNextPrompt = () => {
    const lastLater = Number(localStorage.getItem(LATER_KEY) || 0);
    const elapsed = Date.now() - lastLater;
    if (!lastLater || elapsed >= COOLDOWN_MS) {
      setTimeout(showBanner, 800);
    } else {
      setTimeout(showBanner, COOLDOWN_MS - elapsed);
    }
  };

  window.addEventListener("beforeinstallprompt", (e) => {
    e.preventDefault();
    window.__rosyDeferredPrompt = e;
    scheduleNextPrompt();
  });

  window.addEventListener("appinstalled", () => {
    window.__rosyDeferredPrompt = null;
    localStorage.setItem(INSTALLED_KEY, "1");
    banner.style.display = "none";
  });

  document.getElementById("rosyInstallNowBtn")?.addEventListener("click", async () => {
    const promptEvent = window.__rosyDeferredPrompt;
    if (promptEvent) {
      window.__rosyDeferredPrompt = null;
      try {
        await promptEvent.prompt();
        const choice = await promptEvent.userChoice;
        if (choice.outcome === "accepted") {
          localStorage.setItem(INSTALLED_KEY, "1");
          banner.style.display = "none";
        }
      } catch (err) {
        console.error("Install prompt failed:", err);
      }
      return;
    }
    const msg = document.getElementById("rosyInstallMsg");
    if (msg) {
      msg.textContent = "Tap your browser menu (⋮ or Share) and select 'Install app' or 'Add to Home Screen'.";
    }
  });

  document.getElementById("rosyLaterBtn")?.addEventListener("click", () => {
    banner.style.display = "none";
    localStorage.setItem(LATER_KEY, String(Date.now()));
    setTimeout(showBanner, COOLDOWN_MS);
  });

  scheduleNextPrompt();
})();


/* Smart Auto-Hide Header on Mobile Scroll */
(() => {
  const navbar = document.querySelector(".navbar");
  if (!navbar) return;

  navbar.style.transition = "transform 0.25s ease";
  let lastY = window.scrollY || 0;

  window.addEventListener(
    "scroll",
    () => {
      if (window.innerWidth > 960) {
        navbar.style.transform = "";
        return;
      }
      const currentY = window.scrollY || 0;
      if (currentY > lastY && currentY > 80) {
        navbar.style.transform = "translateY(-100%)";
      } else {
        navbar.style.transform = "translateY(0)";
      }
      lastY = currentY <= 0 ? 0 : currentY;
    },
    { passive: true }
  );
})();
