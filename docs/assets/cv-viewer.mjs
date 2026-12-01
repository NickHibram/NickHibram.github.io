import { AnnotationEditorType, AnnotationMode, GlobalWorkerOptions, getDocument } from "./pdfjs/pdf.min.mjs";
import { EventBus, PDFLinkService, PDFViewer } from "./pdfjs/pdf_viewer.mjs";

GlobalWorkerOptions.workerSrc = new URL("./pdfjs/pdf.worker.min.mjs", import.meta.url).href;

async function openCV() {
  const file = document.getElementById("pdf-file").href;
  const viewport = document.getElementById("pdf-viewport");
  const controls = document.getElementById("pdf-controls");
  const previous = document.getElementById("previous-page");
  const next = document.getElementById("next-page");
  const smaller = document.getElementById("zoom-out");
  const larger = document.getElementById("zoom-in");
  const eventBus = new EventBus();
  const linkService = new PDFLinkService({ eventBus });
  const viewer = new PDFViewer({
    container: viewport,
    eventBus,
    linkService,
    annotationMode: AnnotationMode.ENABLE,
    annotationEditorMode: AnnotationEditorType.DISABLE,
    imageResourcesPath: new URL("./pdfjs/images/", import.meta.url).href,
  });
  const pdf = await getDocument({ url: file, isEvalSupported: false }).promise;
  linkService.setViewer(viewer);
  linkService.setDocument(pdf);

  function updateControls() {
    const page = viewer.currentPageNumber;
    previous.disabled = page === 1;
    next.disabled = page === pdf.numPages;
    smaller.disabled = viewer.currentScale <= 0.25;
    larger.disabled = viewer.currentScale >= 4;
    document.getElementById("page-status").value = page + " / " + pdf.numPages;
  }

  eventBus.on("pagesinit", () => {
    viewer.currentScaleValue = "page-width";
    updateControls();
  });
  eventBus.on("pagerendered", ({ error }) => {
    if (error) return;
    document.getElementById("pdf-fallback").hidden = true;
    controls.hidden = false;
  });
  eventBus.on("pagechanging", updateControls);
  eventBus.on("scalechanging", updateControls);
  previous.addEventListener("click", () => { viewer.currentPageNumber -= 1; });
  next.addEventListener("click", () => { viewer.currentPageNumber += 1; });
  smaller.addEventListener("click", () => { viewer.currentScale = Math.max(0.25, viewer.currentScale / 1.25); });
  larger.addEventListener("click", () => { viewer.currentScale = Math.min(4, viewer.currentScale * 1.25); });
  document.getElementById("fit-width").addEventListener("click", () => { viewer.currentScaleValue = "page-width"; });
  let lastWidth = viewport.clientWidth;
  new ResizeObserver(() => {
    if (viewport.clientWidth !== lastWidth && viewer.currentScaleValue === "page-width") {
      viewer.currentScaleValue = "page-width";
    }
    lastWidth = viewport.clientWidth;
  }).observe(viewport);
  viewer.setDocument(pdf);
}

// Local file previews and older browsers can use the native PDF embed.
if (location.protocol !== "file:") {
  openCV().catch(error => console.warn("Using the browser’s native CV viewer.", error));
}
