document.addEventListener("DOMContentLoaded", () => {
  // Mobile navigation toggle
  const navToggle = document.getElementById("nav-toggle");
  const navLinks = document.getElementById("nav-links");

  if (navToggle && navLinks) {
    navToggle.addEventListener("click", () => {
      const isOpen = navLinks.classList.toggle("open");
      navToggle.setAttribute("aria-expanded", String(isOpen));
    });

    navLinks.querySelectorAll("a").forEach((link) => {
      link.addEventListener("click", () => {
        navLinks.classList.remove("open");
        navToggle.setAttribute("aria-expanded", "false");
      });
    });
  }

  // Expandable project documentation cards
  const detailCards = document.querySelectorAll(".project-detail-card");

  function setCardOpen(card, open) {
    card.classList.toggle("is-open", open);
    const btn = card.querySelector(".project-detail-header");
    if (btn) {
      btn.setAttribute("aria-expanded", String(open));
    }
  }

  detailCards.forEach((card) => {
    const headerBtn = card.querySelector(".project-detail-header");
    if (headerBtn) {
      headerBtn.addEventListener("click", () => {
        const isOpen = card.classList.contains("is-open");
        setCardOpen(card, !isOpen);
      });
    }
  });

  const expandAllBtn = document.getElementById("expand-all-btn");
  const collapseAllBtn = document.getElementById("collapse-all-btn");

  if (expandAllBtn) {
    expandAllBtn.addEventListener("click", () => {
      detailCards.forEach((card) => setCardOpen(card, true));
    });
  }

  if (collapseAllBtn) {
    collapseAllBtn.addEventListener("click", () => {
      detailCards.forEach((card) => setCardOpen(card, false));
    });
  }

  // Auto-open target project documentation card when clicking an anchor link
  function openTargetProjectFromHash(hash) {
    if (!hash || !hash.startsWith("#project-0")) return;
    const target = document.querySelector(hash);
    if (target && target.classList.contains("project-detail-card")) {
      setCardOpen(target, true);
    }
  }

  document.querySelectorAll('a[href^="#project-0"]').forEach((link) => {
    link.addEventListener("click", () => {
      const hash = link.getAttribute("href");
      openTargetProjectFromHash(hash);
    });
  });

  if (window.location.hash) {
    openTargetProjectFromHash(window.location.hash);
  }

  // Copy-to-clipboard buttons for code blocks
  document.querySelectorAll(".copy-btn").forEach((button) => {
    button.addEventListener("click", async () => {
      const block = button.closest(".code-block");
      const codeEl = block ? block.querySelector("pre code") : null;
      if (!codeEl) return;

      const text = codeEl.textContent || "";
      const labelEl = button.querySelector(".copy-label");

      try {
        await navigator.clipboard.writeText(text);
        button.classList.add("copied");
        if (labelEl) labelEl.textContent = "Copied";
      } catch {
        // Fallback for non-secure local file:// contexts
        const textarea = document.createElement("textarea");
        textarea.value = text;
        textarea.style.position = "fixed";
        textarea.style.opacity = "0";
        document.body.appendChild(textarea);
        textarea.select();
        document.execCommand("copy");
        document.body.removeChild(textarea);
        button.classList.add("copied");
        if (labelEl) labelEl.textContent = "Copied";
      }

      setTimeout(() => {
        button.classList.remove("copied");
        if (labelEl) labelEl.textContent = "Copy";
      }, 1800);
    });
  });

  // Back-to-top button visibility and action
  const backToTopBtn = document.getElementById("back-to-top");
  if (backToTopBtn) {
    window.addEventListener(
      "scroll",
      () => {
        backToTopBtn.classList.toggle("visible", window.scrollY > 360);
      },
      { passive: true }
    );

    backToTopBtn.addEventListener("click", () => {
      window.scrollTo({ top: 0, behavior: "smooth" });
    });
  }
});
