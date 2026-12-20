/* FarWorlds — ad loader. ChatGPT ads order (20 Dec 2026): exactly ONE
   Native slot per content page, near the tool/result. No banner,
   page-top, in-content, page-bottom, popunder, social bar or smartlink.
   Existing Adsterra Native key only (website 6270517); never invented.
   Empty/unfilled slot removes itself. */
window.ADS_CONFIG = {
  slots: {
    "native": "<script async fetchpriority=\"high\" data-cfasync=\"false\" src=\"https://bauval.org/21/646e6c20a68ab63a744da9b5482ea151/invoke.js\"></script><div id=\"container-646e6c20a68ab63a744da9b5482ea151\"></div>"
  }
};
/* Kept inert for compatibility: no smartlink on this site. */
window.noteGenuineDownload = function () { return false; };

(function () {
  var AD_FREE = { "/about/": 1, "/privacy/": 1, "/404.html": 1 };
  function place() {
    /* Remove every non-Native slot and any duplicate Native slots. */
    var natives = [];
    document.querySelectorAll(".ad-slot[data-slot]").forEach(function (el) {
      if (el.getAttribute("data-slot") === "native") natives.push(el);
      else el.remove();
    });
    natives.slice(1).forEach(function (el) { el.remove(); });
    if (typeof location !== "undefined" && AD_FREE[location.pathname]) {
      natives.forEach(function (el) { el.remove(); });
      return null;
    }
    if (natives.length) return natives[0];
    /* Old cached page with no Native: insert one near tool/result. */
    var n = document.createElement("div");
    n.className = "ad-slot"; n.setAttribute("data-slot", "native");
    var tool = document.querySelector("[data-explorer],[data-compare],[data-travel],[data-random],[data-size],[data-proxima],.tool,.cards,.tbl-wrap,main section");
    if (tool && tool.parentNode) tool.insertAdjacentElement("afterend", n);
    else {
      var main = document.querySelector("main");
      if (main) main.appendChild(n);
    }
    return n;
  }
  function run() {
    var el = place();
    var code = window.ADS_CONFIG && window.ADS_CONFIG.slots.native;
    if (!el || !code || (typeof getComputedStyle !== "undefined" && getComputedStyle(el).display === "none")) {
      if (el && !code) el.remove();
      return;
    }
    var label = document.createElement("div");
    label.className = "ad-label"; label.textContent = "Advertisement";
    var body = document.createElement("div");
    body.className = "ad-body"; body.innerHTML = code;
    el.appendChild(label); el.appendChild(body);
    var tries = 0;
    var t = setInterval(function () {
      tries++;
      var filled = false;
      el.querySelectorAll("iframe").forEach(function (f) { if (f.offsetHeight > 0) filled = true; });
      el.querySelectorAll("[id^='container-']").forEach(function (c) {
        if (c.childElementCount > 0 && c.offsetHeight > 0) filled = true;
      });
      if (filled) { el.classList.add("filled"); clearInterval(t); }
      else if (tries >= 40) { clearInterval(t); el.remove(); } /* 20s */
    }, 500);
    Array.prototype.slice.call(body.querySelectorAll("script")).forEach(function (old) {
      var s = document.createElement("script");
      for (var i = 0; i < old.attributes.length; i++)
        s.setAttribute(old.attributes[i].name, old.attributes[i].value);
      if (old.textContent) s.textContent = old.textContent;
      old.replaceWith(s);
    });
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", run);
  else run();
})();
