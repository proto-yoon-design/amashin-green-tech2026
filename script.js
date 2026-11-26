"use strict";

/* XD에는 링크 목적지가 포함되어 있지 않습니다. 실제 URL을 아래에 입력하세요.
 * 비워 두면 등록 버튼은 준비 상태, 푸터 항목은 일반 텍스트로 표시됩니다.
 * HTML/CSS와 고정 배경은 JavaScript 없이도 동작합니다.
 */
const EVENT_LINKS = Object.freeze({
  registrationUrl: "https://area31.smp.ne.jp/area/is?SMPFORM=qila-mcmeof-e2ce5c3ebee7bd1abad81501f1178f42",
  privacyUrl: "https://www.amashin.co.jp/infohogo/index.html",
  companyUrl: "https://www.amashin.co.jp/index.html",
});

function getHttpUrl(value) {
  if (!value) return null;
  try {
    const url = new URL(value);
    return ["https:", "http:"].includes(url.protocol) ? url.href : null;
  } catch {
    return null;
  }
}

// External destinations open in a new tab.
function openInNewTab(link) {
  link.target = "_blank";
  link.rel = "noopener noreferrer";
}

const registrationUrl = getHttpUrl(EVENT_LINKS.registrationUrl);
if (registrationUrl) {
  document.querySelectorAll("[data-registration-link], [data-registration-destination]").forEach((link) => {
    link.href = registrationUrl;
    openInNewTab(link);
    link.hidden = false;
  });
  document.querySelector(".registration-pending").hidden = true;
}

document.querySelectorAll("[data-footer-link]").forEach((placeholder) => {
  const url = getHttpUrl(EVENT_LINKS[placeholder.dataset.footerLink]);
  if (!url) return;
  const link = document.createElement("a");
  link.href = url;
  openInNewTab(link);
  link.textContent = placeholder.textContent;
  placeholder.replaceWith(link);
});

// Exhibitor logos open a detail modal (name, logo, description and homepage from the card's data-* attributes).
const exhibitorModal = document.getElementById("exhibitor-modal");
if (exhibitorModal && typeof exhibitorModal.showModal === "function") {
  const modalName = exhibitorModal.querySelector(".exhibitor-modal-name");
  const modalLogo = exhibitorModal.querySelector(".exhibitor-modal-logo");
  const modalLogoText = exhibitorModal.querySelector(".exhibitor-modal-logo-text");
  const modalDescription = exhibitorModal.querySelector(".exhibitor-modal-description");
  const modalLink = exhibitorModal.querySelector(".exhibitor-modal-link");

  function openExhibitor(card) {
    if (exhibitorModal.open) return;
    const logo = card.querySelector("img");
    modalName.textContent = card.dataset.exhibitorName;
    modalDescription.textContent = card.dataset.exhibitorDescription;
    // Exhibitors without a logo yet show their name in the logo card instead.
    modalLogo.hidden = !logo;
    modalLogoText.hidden = Boolean(logo);
    if (logo) modalLogo.src = logo.currentSrc || logo.src;
    else modalLogoText.textContent = card.dataset.exhibitorName;
    // Only exhibitors with a homepage URL get the link.
    const url = getHttpUrl(card.dataset.exhibitorUrl);
    modalLink.hidden = !url;
    if (url) modalLink.href = url;
    exhibitorModal.showModal();
    exhibitorModal.scrollTop = 0;
    fitName();
  }

  document.querySelectorAll("button.exhibitor-card").forEach((card) => {
    card.addEventListener("click", () => openExhibitor(card));
  });

  // Company names stay on one line: shrink the font until the name fits (14px minimum).
  function fitName() {
    modalName.style.fontSize = "";
    let size = parseFloat(getComputedStyle(modalName).fontSize);
    while (modalName.scrollWidth > modalName.clientWidth && size > 14) {
      size -= 1;
      modalName.style.fontSize = `${size}px`;
    }
  }


  exhibitorModal.querySelector("[data-modal-close]").addEventListener("click", () => exhibitorModal.close());
  // The dialog fills the screen (it's the scroll area); clicks outside the white box close it.
  exhibitorModal.addEventListener("click", (event) => {
    if (!event.target.closest(".exhibitor-modal-box")) exhibitorModal.close();
  });
}

// Back-to-top button: appears once the page has been scrolled past most of the first screen.
const pageTop = document.querySelector("[data-page-top]");
if (pageTop) {
  const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)");
  const update = () => pageTop.classList.toggle("is-visible", window.scrollY > window.innerHeight * 0.6);
  window.addEventListener("scroll", update, { passive: true });
  window.addEventListener("resize", update);
  update();
  pageTop.addEventListener("click", () => {
    window.scrollTo({ top: 0, behavior: reduceMotion.matches ? "auto" : "smooth" });
    document.querySelector(".brand")?.focus({ preventScroll: true });
  });
}
