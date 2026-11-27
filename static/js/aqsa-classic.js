(() => {
  "use strict";
  const track = document.getElementById("aqsa-carousel-track");
  if (!track) return;
  const slides = Array.from(track.querySelectorAll(".aqsa-carousel-slide"));
  const dots = Array.from(document.querySelectorAll("[data-aqsa-slide]"));
  const reduced = window.matchMedia("(prefers-reduced-motion: reduce)");
  const select = (index) => {
    dots.forEach((dot, i) => {
      const selected = i === index;
      dot.classList.toggle("is-current", selected);
      dot.setAttribute("aria-pressed", String(selected));
    });
  };
  const go = (index) => {
    if (!slides[index]) return;
    track.scrollTo({
      left: slides[index].offsetLeft - slides[0].offsetLeft,
      behavior: reduced.matches ? "instant" : "smooth"
    });
    select(index);
  };
  dots.forEach((dot) => dot.addEventListener("click", () => {
    go(Number(dot.getAttribute("data-aqsa-slide")));
  }));
  let queued = false;
  track.addEventListener("scroll", () => {
    if (queued) return;
    queued = true;
    requestAnimationFrame(() => {
      const x = track.scrollLeft;
      const index = slides.reduce((best, slide, i) => {
        const target = slide.offsetLeft - slides[0].offsetLeft;
        const prev = slides[best].offsetLeft - slides[0].offsetLeft;
        return Math.abs(target - x) < Math.abs(prev - x) ? i : best;
      }, 0);
      select(index);
      queued = false;
    });
  }, {passive: true});
  select(0);
})();
