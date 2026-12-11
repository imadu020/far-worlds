/* FarWorlds — ad loader (fleet pattern).
   Adsterra website 6270517 (registered 11 Dec 2026, Approved) — the site's
   own invoke keys are pasted into ADS_CONFIG below exactly like sibling sites.
   page-top = 728x90 banner · page-bottom = 300x250 banner + Native banner ·
   in-content = 300x250. No popunder, no social bar — ever.
   Empty slots remove themselves. */
window.ADS_CONFIG = {
  slots: {
    "page-top": "<script>atOptions={'key':'ba9fb72e4c0f34d0d2b3d0c38fe09c00','format':'iframe','height':90,'width':728,'params':{}};</script><script data-cfasync=\"false\" src=\"https://bauval.org/22/ba9fb72e4c0f34d0d2b3d0c38fe09c00/invoke.js\"></script>",
    "page-bottom": "<script>atOptions={'key':'3f5629145818378332074f806c61b144','format':'iframe','height':250,'width':300,'params':{}};</script><script data-cfasync=\"false\" src=\"https://bauval.org/22/3f5629145818378332074f806c61b144/invoke.js\"></script><script async fetchpriority=\"high\" data-cfasync=\"false\" src=\"https://bauval.org/21/646e6c20a68ab63a744da9b5482ea151/invoke.js\"></script><div id=\"container-646e6c20a68ab63a744da9b5482ea151\"></div>",
    "in-content": "<script>atOptions={'key':'3f5629145818378332074f806c61b144','format':'iframe','height':250,'width':300,'params':{}};</script><script data-cfasync=\"false\" src=\"https://bauval.org/22/3f5629145818378332074f806c61b144/invoke.js\"></script>"
  },
  /* Smartlink placement 32792763 exists but stays UNWIRED: this site has no
     genuine download/export, so there is no honest hook for it and no footer
     link is rendered. noteGenuineDownload() below stays inert. */
  smartlink: ""
};
/* Genuine-download Smartlink hook (fleet pattern): inert while
   ADS_CONFIG.smartlink is empty; never blocks or fakes anything, never throws. */
window.noteGenuineDownload = function () {
  try {
    var url = (window.ADS_CONFIG || {}).smartlink;
    if (!url) return false;
    if (window.sessionStorage.getItem("fw-smartlink-shown")) return false;
    window.sessionStorage.setItem("fw-smartlink-shown", "1");
    window.open(url, "_blank", "noopener");
    return true;
  } catch (e) { return false; }
};
(function () {
  var cfg = window.ADS_CONFIG || { slots: {} };
  function fill(slot) {
    var code = cfg.slots[slot.getAttribute("data-slot")];
    if (!code) return false;
    var label = document.createElement("div");
    label.className = "ad-label";
    label.textContent = "Advertisement";
    slot.appendChild(label);
    var box = document.createElement("div");
    box.innerHTML = code;
    slot.appendChild(box);
    box.querySelectorAll("script").forEach(function (old) {
      var s = document.createElement("script");
      for (var i = 0; i < old.attributes.length; i++) {
        s.setAttribute(old.attributes[i].name, old.attributes[i].value);
      }
      s.textContent = old.textContent;
      old.replaceWith(s);
    });
    slot.classList.add("filled");
    return true;
  }
  function run() {
    document.querySelectorAll(".ad-slot[data-slot]").forEach(function (slot) {
      if (!fill(slot)) {
        setTimeout(function () { slot.remove(); }, 4500);
      }
    });
  }
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", run);
  } else { run(); }
})();
