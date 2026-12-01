// Fade only when entries remain below the visible part of the list.
for (const panel of document.querySelectorAll(".update-scroll")) {
  function updateScrollHint() {
    const overflow = panel.scrollHeight - panel.clientHeight;
    panel.classList.toggle("more-below", overflow - panel.scrollTop > 2);
    panel.tabIndex = overflow > 2 ? 0 : -1;
  }
  panel.addEventListener("scroll", updateScrollHint, { passive: true });
  const observer = new ResizeObserver(updateScrollHint);
  observer.observe(panel);
  observer.observe(panel.firstElementChild);
  updateScrollHint();
}
