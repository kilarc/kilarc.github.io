document.querySelectorAll("[data-cw2-reader]").forEach((reader) => {
  const source = reader.querySelector(".cw2-reader__source");
  if (!source.querySelector(":scope > h2")) return;

  const navigation = reader.querySelector(".cw2-reader__nav");
  const progress = navigation.querySelector("output");
  const mediaDialog = reader.querySelector(".cw2-media-dialog");
  const dialogTitle = mediaDialog.querySelector("#cw2-media-dialog-title");
  const dismissMedia = mediaDialog.querySelector("button");
  const expandedImage = mediaDialog.querySelector(":scope > img");
  const expandedVideo = mediaDialog.querySelector(".cw2-media-dialog__video");
  const videoCredit = mediaDialog.querySelector(".cw2-media-dialog__credit");
  const expandedReading = mediaDialog.querySelector(".cw2-media-dialog__reading");
  const reading = reader.closest(".cw2-reading");
  const readingCard = reading.querySelector("[data-cw2-related-reading]");
  const readingLink = readingCard?.querySelector("p a");
  const videoCard = reading.querySelector("#before-you-read");
  const smallPlayer = videoCard?.querySelector("iframe, video");
  const videoSource = smallPlayer?.getAttribute("src");
  const videoLink = videoCard?.querySelector(".cw2-media-card__credit a");
  const expandVideo = videoCard?.querySelector("button[data-cw2-open-video]");
  const canExpand = typeof mediaDialog.showModal === "function";
  const buttons = Array.from(navigation.querySelectorAll("[data-cw2-step]"));
  const motion = window.matchMedia("(prefers-reduced-motion: reduce)");
  const desktop = window.matchMedia("(min-width: 1024px)");
  const masthead = document.querySelector(".masthead");
  const slides = [];
  const footnoteAnchors = source.querySelectorAll(".cw2-footnote-anchor");
  const footnotePreview = document.createElement("span");
  let activeFootnote = null;
  let footnoteTimer;
  let current = -1;
  let slideAnimation;

  function hideFootnotePreview() {
    clearTimeout(footnoteTimer);
    footnotePreview.hidden = true;
    activeFootnote = null;
  }

  if (footnoteAnchors.length) {
    footnotePreview.className = "cw2-footnote-preview";
    footnotePreview.setAttribute("aria-hidden", "true");
    footnotePreview.hidden = true;
    reader.append(footnotePreview);

    function scheduleFootnoteHide() {
      clearTimeout(footnoteTimer);
      footnoteTimer = setTimeout(hideFootnotePreview, 150);
    }

    function positionFootnotePreview() {
      if (!activeFootnote) return;
      const rect = activeFootnote.getBoundingClientRect();
      if (rect.bottom <= 0 || rect.top >= window.innerHeight) {
        hideFootnotePreview();
        return;
      }
      const { offsetWidth: width, offsetHeight: height } = footnotePreview;
      const left = Math.max(12, Math.min(rect.left + rect.width / 2 - width / 2, window.innerWidth - width - 12));
      const top = rect.top >= height + 12 ? rect.top - height - 6 : rect.bottom + 6;
      footnotePreview.style.left = `${left}px`;
      footnotePreview.style.top = `${Math.max(6, Math.min(top, window.innerHeight - height - 6))}px`;
    }

    footnoteAnchors.forEach((anchor) => {
      const ref = anchor.querySelector('[role="doc-noteref"]');
      const note = document.getElementById(ref.hash.slice(1));
      if (!note) return;
      const noteText = note.textContent.trim().replace(/^\[\d+\]\s*/, "");

      function showFootnotePreview() {
        clearTimeout(footnoteTimer);
        activeFootnote = ref;
        footnotePreview.textContent = noteText;
        footnotePreview.hidden = false;
        positionFootnotePreview();
      }

      anchor.addEventListener("pointerenter", (event) => {
        if (event.pointerType === "mouse") showFootnotePreview();
      });
      anchor.addEventListener("pointerleave", scheduleFootnoteHide);
      ref.addEventListener("focus", () => {
        if (ref.matches(":focus-visible")) showFootnotePreview();
      });
      ref.addEventListener("blur", scheduleFootnoteHide);
      ref.addEventListener("click", hideFootnotePreview);
    });

    footnotePreview.addEventListener("pointerenter", () => clearTimeout(footnoteTimer));
    footnotePreview.addEventListener("pointerleave", scheduleFootnoteHide);
    window.addEventListener("scroll", positionFootnotePreview, { passive: true });
    window.addEventListener("resize", positionFootnotePreview);
    window.addEventListener("keydown", (event) => {
      if (event.key === "Escape") hideFootnotePreview();
    });
  }

  function showImage(figure) {
    const image = figure.querySelector("img");
    const label = figure.querySelector("figcaption strong");
    dialogTitle.textContent = label?.textContent || image.alt || "Expanded image";
    dismissMedia.textContent = "×";
    dismissMedia.setAttribute("aria-label", "Close image");
    expandedImage.alt = image.alt;
    expandedImage.src = image.currentSrc || image.src;
    expandedImage.hidden = false;
    mediaDialog.showModal();
  }

  function showVideo() {
    dialogTitle.textContent = "Before you read";
    dismissMedia.textContent = "Minimize ×";
    dismissMedia.setAttribute("aria-label", "Minimize video");
    const largePlayer = smallPlayer.cloneNode(false);
    largePlayer.loading = "eager";
    largePlayer.src = videoSource;
    smallPlayer.pause?.();
    smallPlayer.removeAttribute("src");
    expandedVideo.append(largePlayer);
    expandedVideo.hidden = false;
    if (videoLink) {
      videoCredit.href = videoLink.href;
      videoCredit.textContent = videoLink.textContent;
      videoCredit.hidden = false;
    }
    mediaDialog.classList.add("cw2-media-dialog--video");
    mediaDialog.showModal();
  }

  function showRelatedReading() {
    dialogTitle.textContent = "Read next";
    dismissMedia.textContent = "×";
    dismissMedia.setAttribute("aria-label", "Close related reading");
    expandedReading.href = readingLink.href;
    expandedReading.querySelector("strong").textContent = readingLink.textContent;
    const previewImage = readingCard.querySelector("img");
    if (previewImage) {
      const image = expandedReading.querySelector("img");
      image.src = previewImage.currentSrc || previewImage.src;
      image.hidden = false;
    }
    expandedReading.hidden = false;
    mediaDialog.classList.add("cw2-media-dialog--reading");
    mediaDialog.showModal();
  }

  mediaDialog.addEventListener("click", (event) => {
    if (event.target === mediaDialog) mediaDialog.close();
  });
  mediaDialog.addEventListener("close", () => {
    if (mediaDialog.open) return;
    if (!expandedVideo.hidden) {
      expandedVideo.replaceChildren();
      smallPlayer.src = videoSource;
    }
    expandedVideo.hidden = true;
    videoCredit.hidden = true;
    expandedReading.hidden = true;
    expandedImage.hidden = true;
    expandedImage.removeAttribute("src");
    mediaDialog.classList.remove("cw2-media-dialog--video", "cw2-media-dialog--reading");
  });

  function addSlide(heading) {
    const section = document.createElement("section");
    section.className = "cw2-reader__card";
    section.setAttribute("aria-labelledby", heading.id);
    const text = document.createElement("div");
    text.className = "cw2-reader__text";
    const body = document.createElement("div");
    body.className = "cw2-reader__body";
    body.append(text);
    section.append(heading, body);
    slides.push({ section, heading, body, text, media: [], mediaOpen: true });
    return slides[slides.length - 1];
  }

  const introduction = document.createElement("h2");
  introduction.id = "introduction";
  introduction.textContent = "Introduction";
  let slide = source.firstElementChild?.matches("h2") ? null : addSlide(introduction);
  Array.from(source.children).forEach((element) => {
    if (element.matches("h2")) {
      slide = addSlide(element);
    } else if (element.matches("figure.cw2-figure") && element.querySelector("img")) {
      slide.media.push(element);
    } else {
      slide.text.append(element);
    }
  });

  function alignLeftPanel() {
    const panel = slides[current]?.panel;
    if (!panel?.classList.contains("cw2-reader__media--left") || panel.hidden) return;
    const right = Math.floor(reader.getBoundingClientRect().left) - 2;
    const width = Math.min(right - 2, 560);
    panel.style.setProperty("--cw2-panel-left", `${right - width}px`);
    panel.style.setProperty("--cw2-panel-width", `${width}px`);

    const readerTop = Math.ceil(navigation.getBoundingClientRect().top);
    const mastheadBottom = Math.ceil(masthead?.getBoundingClientRect().bottom ?? 0);
    const contentHeight = panel.scrollHeight + panel.offsetHeight - panel.clientHeight;
    const preferredTop = slides[current].media.length === 1
      ? Math.round((mastheadBottom + window.innerHeight - contentHeight) / 2)
      : Math.min(readerTop, mastheadBottom + 64);
    const top = Math.max(mastheadBottom + 8, Math.min(preferredTop, window.innerHeight - contentHeight - 8));
    panel.style.setProperty("--cw2-panel-top", `${top}px`);
  }

  function placeMedia(slide, open) {
    const onLeft = open && desktop.matches;
    const destination = onLeft ? reader : slide.body;
    if (slide.panel.parentElement !== destination) {
      destination.prepend(slide.panel);
    }
    slide.panel.classList.toggle("cw2-reader__media--left", onLeft);
    if (onLeft) alignLeftPanel();
  }

  function setMediaOpen(slide, open) {
    slide.mediaOpen = open;
    slide.toggle.setAttribute("aria-expanded", String(open));
    slide.toggle.textContent = open ? "Hide media" : "Show media";
    slide.panel.hidden = !open;
    placeMedia(slide, open);
  }

  slides.forEach((item) => {
    const { section, heading, body, media } = item;
    section.hidden = true;
    source.append(section);
    if (!media.length) return;

    const toggle = document.createElement("button");
    toggle.type = "button";
    toggle.className = "cw2-reader__media-toggle";
    section.insertBefore(toggle, body);
    item.toggle = toggle;

    const panel = document.createElement("div");
    panel.className = "cw2-reader__media";
    panel.hidden = true;
    panel.id = `cw2-media-${heading.id}`;
    body.prepend(panel);
    item.panel = panel;
    toggle.setAttribute("aria-controls", panel.id);
    toggle.addEventListener("click", () => setMediaOpen(item, !item.mediaOpen));

    media.forEach((element) => {
      const image = element.querySelector("img");
      image?.addEventListener("load", alignLeftPanel);
      if (image && canExpand) {
        const zoom = document.createElement("button");
        zoom.type = "button";
        zoom.className = "cw2-image-zoom";
        zoom.setAttribute("aria-haspopup", "dialog");
        zoom.title = "Enlarge image";
        const hint = document.createElement("span");
        hint.className = "cw2-image-zoom__hint";
        hint.textContent = "Click the image to enlarge.";
        image.before(zoom);
        zoom.append(image, hint);
        zoom.addEventListener("click", () => showImage(element));
      }
      panel.append(element);
    });
  });

  function show(index, animate = false, direction = index > current ? 1 : -1) {
    if (index < 0 || index >= slides.length || index === current) return false;
    hideFootnotePreview();
    const previous = slides[current];
    slideAnimation?.cancel();
    if (previous) {
      previous.section.hidden = true;
      previous.section.querySelectorAll(".cw2-media-card iframe[src]").forEach((frame) => {
        frame.dataset.cw2Src = frame.getAttribute("src");
        frame.removeAttribute("src");
      });
      previous.section.querySelectorAll(".cw2-media-card video").forEach((video) => video.pause());
      if (previous.media.length) {
        previous.panel.hidden = true;
        placeMedia(previous, false);
      }
    }

    current = index;
    const next = slides[current];
    const { section, media } = next;
    section.hidden = false;
    section.querySelectorAll(".cw2-media-card iframe[data-cw2-src]").forEach((frame) => {
      frame.src = frame.dataset.cw2Src;
    });
    if (media.length) setMediaOpen(next, next.mediaOpen);
    progress.textContent = `${index + 1} / ${slides.length}`;
    if (animate && !motion.matches && section.animate) {
      slideAnimation = section.animate([
        { opacity: 0, transform: `translateX(${direction * 24}px)` },
        { opacity: 1, transform: "translateX(0)" }
      ], { duration: 220, easing: "ease-out" });
    }
    return true;
  }

  function showLinkTarget() {
    const target = document.getElementById(location.hash.slice(1));
    if (!target) return;
    const index = slides.findIndex(({ section }) => section.contains(target));
    if (show(index)) target.scrollIntoView();
  }

  buttons.forEach((button) => {
    button.addEventListener("click", () => {
      const scrolled = reader.getBoundingClientRect().top < navigation.getBoundingClientRect().top - 2;
      const step = Number(button.dataset.cw2Step);
      const target = (current + step + slides.length) % slides.length;
      if (!show(target, true, step)) return;
      if (scrolled) reader.scrollIntoView();
      if (step <= 0 || !canExpand) return;
      const next = slides[target];
      if (next.heading.id === "references" && readingLink) {
        showRelatedReading();
      } else if (next.media.length) {
        if (!next.mediaOpen) setMediaOpen(next, true);
        showImage(next.media[0]);
      }
    });
  });

  navigation.hidden = false;
  desktop.addEventListener("change", () => {
    const slide = slides[current];
    if (slide?.media.length) placeMedia(slide, slide.mediaOpen);
  });
  if (typeof ResizeObserver !== "undefined") {
    new ResizeObserver(alignLeftPanel).observe(reader);
  }
  window.addEventListener("resize", alignLeftPanel);
  window.addEventListener("hashchange", showLinkTarget);
  if (canExpand && videoSource) {
    expandVideo.hidden = false;
    reading.addEventListener("click", (event) => {
      if (!event.target.closest("[data-cw2-open-video]")) return;
      event.preventDefault();
      showVideo();
    });
  }
  source.addEventListener("click", (event) => {
    const figureLink = event.target.closest("[data-cw2-open-figure]");
    if (figureLink && canExpand && !event.ctrlKey && !event.metaKey && !event.shiftKey && !event.altKey) {
      const figure = document.getElementById(figureLink.hash.slice(1));
      if (figure) {
        event.preventDefault();
        const currentSlide = slides[current];
        if (!currentSlide.mediaOpen) setMediaOpen(currentSlide, true);
        showImage(figure);
        return;
      }
    }
    const link = event.target.closest('a[href^="#note-"]');
    if (!link || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
    const target = document.getElementById(link.hash.slice(1));
    const index = slides.findIndex(({ section }) => section.contains(target));
    if (index < 0) return;
    event.preventDefault();
    show(index);
    if (location.hash !== link.hash) history.pushState(null, "", link.hash);
    target.scrollIntoView({ block: "center" });
  });
  showLinkTarget();
  if (current === -1) show(0);
  if (!location.hash && canExpand && videoSource) showVideo();
});
