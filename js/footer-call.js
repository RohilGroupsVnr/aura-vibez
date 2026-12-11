(function () {
  var PHONE_DISPLAY = "+91 95145 09053";
  var PHONE_TEL = "+919514509053";

  function addCallIcon() {
    var rows = document.querySelectorAll(".aura-social, .footer .social, footer .social");
    rows.forEach(function (row) {
      if (row.querySelector(".aura-call-icon")) return;
      var a = document.createElement("a");
      a.href = "tel:" + PHONE_TEL;
      a.className = "aura-call-icon";
      a.title = PHONE_DISPLAY;
      a.setAttribute("aria-label", "Call us at " + PHONE_DISPLAY);
      a.innerHTML = '<i class="fa-solid fa-phone"></i>';
      row.appendChild(a);
    });
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", addCallIcon);
  } else {
    addCallIcon();
  }
})();