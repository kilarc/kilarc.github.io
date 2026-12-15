document.querySelectorAll("[data-cw2-reader]").forEach((reader) => {
  const source = reader.querySelector(".cw2-reader__source");
  if (!source.querySelector(":scope > h2")) return;

  const navigation = reader.querySelector(".cw2-reader__nav");
  const progress = navigation.querySelector("output");
  const imageDialog = reader.querySelector(".cw2-image-dialog");
  const expandedImage = imageDialog?.querySelector("img");
  imageDialog?.addEventListener("click", (event) => {
    if (event.target === imageDialog) imageDialog.close();
  });
  imageDialog?.addEventListener("close", () => {
    if (!imageDialog.open) expandedImage.removeAttribute("src");
  });
  const buttons = Array.from(navigation.querySelectorAll("[data-cw2-step]"));
  const motion = window.matchMedia("(prefers-reduced-motion: reduce)");
  const desktop = window.matchMedia("(min-width: 1024px)");
  const profileName = reader.closest("#main")?.querySelector(".sidebar .author__content");
  const profileLinks = profileName?.parentElement.querySelector(".author__urls-wrapper");
  const slides = [];
  let current = -1;
  let slideAnimation;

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
    slides.push({ section, heading, body, text, media: [], selected: 0, mediaOpen: true });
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
    if (!panel?.classList.contains("cw2-reader__media--left")) return;
    const right = Math.floor(reader.getBoundingClientRect().left) - 2;
    const width = Math.min(right - 2, 400);
    const top = Math.ceil(profileName.getBoundingClientRect().top);
    panel.style.setProperty("--cw2-panel-left", `${right - width}px`);
    panel.style.setProperty("--cw2-panel-width", `${width}px`);
    panel.style.setProperty("--cw2-panel-top", `${top}px`);
    const profileBottom = profileLinks?.getBoundingClientRect().bottom ?? profileName.getBoundingClientRect().bottom;
    panel.style.setProperty("--cw2-panel-min-height", `${Math.ceil(profileBottom - top)}px`);
  }

  function placeMedia(slide, open) {
    const onProfile = Boolean(open && profileName && desktop.matches);
    const destination = onProfile ? reader : slide.body;
    if (slide.panel.parentElement !== destination) {
      destination.prepend(slide.panel);
      if (slide.chooser) {
        if (onProfile) slide.panel.append(slide.chooser);
        else slide.panel.prepend(slide.chooser);
      }
    }
    slide.panel.classList.toggle("cw2-reader__media--left", onProfile);
    profileName?.toggleAttribute("inert", onProfile);
    profileLinks?.toggleAttribute("inert", onProfile);
    slide.body.classList.toggle("cw2-reader__body--media-open", open && !onProfile);
    if (onProfile) alignLeftPanel();
  }

  function setMediaOpen(slide, open) {
    slide.mediaOpen = open;
    placeMedia(slide, open);
    slide.toggle.setAttribute("aria-expanded", String(open));
    slide.toggle.textContent = open ? "Hide media" : "Show media";
    slide.panel.hidden = !open;
    slide.media[slide.selected].hidden = !open;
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

    if (media.length > 1) {
      const chooser = document.createElement("div");
      chooser.className = "cw2-reader__media-choices";
      media.forEach((element, index) => {
        const label = element.querySelector("figcaption strong");
        const choice = document.createElement("button");
        choice.type = "button";
        choice.textContent = label?.textContent.trim().replace(/\.$/, "") || `Media ${index + 1}`;
        choice.setAttribute("aria-pressed", String(index === item.selected));
        choice.addEventListener("click", () => {
          if (item.selected === index) return;
          media[item.selected].hidden = true;
          chooser.children[item.selected].setAttribute("aria-pressed", "false");
          item.selected = index;
          choice.setAttribute("aria-pressed", "true");
          element.hidden = false;
        });
        chooser.append(choice);
      });
      panel.append(chooser);
      item.chooser = chooser;
    }
    media.forEach((element) => {
      const image = element.querySelector("img");
      if (image && imageDialog?.showModal) {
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
        zoom.addEventListener("click", () => {
          expandedImage.alt = image.alt;
          expandedImage.src = image.currentSrc || image.src;
          imageDialog.showModal();
        });
      }
      element.hidden = true;
      panel.append(element);
    });
  });

  function show(index, animate = false) {
    if (index < 0 || index >= slides.length || index === current) return false;
    const previous = slides[current];
    const direction = index > current ? 1 : -1;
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
        previous.media[previous.selected].hidden = true;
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
    buttons[0].setAttribute("aria-disabled", String(index === 0));
    buttons[1].setAttribute("aria-disabled", String(index === slides.length - 1));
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
      if (show(current + Number(button.dataset.cw2Step), true) && scrolled) reader.scrollIntoView();
    });
  });

  navigation.hidden = false;
  desktop.addEventListener("change", () => {
    const slide = slides[current];
    if (slide?.media.length) placeMedia(slide, slide.mediaOpen);
  });
  if (profileName && typeof ResizeObserver !== "undefined") {
    const profileLayout = new ResizeObserver(alignLeftPanel);
    profileLayout.observe(profileName.parentElement);
    profileLayout.observe(reader);
  }
  window.addEventListener("resize", alignLeftPanel);
  window.addEventListener("hashchange", showLinkTarget);
  source.addEventListener("click", (event) => {
    const link = event.target.closest('a[href^="#note-"]');
    if (!link || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
    const target = document.getElementById(link.hash.slice(1));
    const index = slides.findIndex(({ section }) => section.contains(target));
    if (index < 0) return;
    event.preventDefault();
    show(index);
    if (slides[index].media.length && !desktop.matches) setMediaOpen(slides[index], false);
    if (location.hash !== link.hash) history.pushState(null, "", link.hash);
    target.scrollIntoView({ block: "center" });
  });
  showLinkTarget();
  if (current === -1) show(0);
});
