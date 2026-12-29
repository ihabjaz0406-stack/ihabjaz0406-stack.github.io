/* Sharm Secrets rebuild - page behaviour. No framework, no build step. */
(function () {
  var SS = window.SS || { lang: "en", i18n: {}, wallets: [], whatsapp: "" };
  var L = SS.i18n || {};
  var CART_KEY = "ss_cart_v1";
  var money = function (n) { return n == null ? (L.price_request || "Price on request") : "$" + n.toFixed(2); };
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var isRTL = document.documentElement.dir === "rtl";

  function readCart() { try { return JSON.parse(localStorage.getItem(CART_KEY) || "[]"); } catch (e) { return []; } }
  function writeCart(c) { localStorage.setItem(CART_KEY, JSON.stringify(c)); paintCount(); }
  function paintCount() {
    var n = readCart().reduce(function (a, i) { return a + (i.qty || 1); }, 0);
    $$("[data-cart-count]").forEach(function (el) { el.textContent = n; });
  }
  function fmtDate(iso) {
    if (!iso) return "";
    var d = new Date(iso + "T00:00:00");
    try { return d.toLocaleDateString(isRTL ? "ar-EG" : "en-GB", { weekday: "short", day: "numeric", month: "short", year: "numeric" }); }
    catch (e) { return iso; }
  }
  function guestsLine(i) {
    var p = [];
    var low = function (w) { return String(w || "").toLowerCase(); };
    var add = function (n, one, many, label) {
      if (!n) return;
      p.push(isRTL ? n + " " + (label || many) : n + " " + (n === 1 ? one : many));
    };
    add(i.adults, "adult", "adults", low(L.adults));
    add(i.children, "child", "children", low(L.children));
    add(i.infants, "infant", "infants", low(L.infants));
    return p.join(" · ") || (L.guests || "Guests");
  }
  function ref() {
    var A = "23456789ABCDEFGHJKMNPQRSTUVWXYZ", s = "";
    var buf = new Uint32Array(6);
    (window.crypto || window.msCrypto).getRandomValues(buf);
    for (var i = 0; i < 6; i++) s += A[buf[i] % A.length];
    return "SS-" + s;
  }

  /* ---------- header: destinations mega menu + language menu ---------- */
  var menuBtn = $("[data-menu]"), megaEl = $("#sitemega");
  var langBtn = $("[data-lang-btn]"), langMenu = $("#langmenu");
  function closeMenus() {
    if (megaEl) megaEl.hidden = true;
    if (menuBtn) menuBtn.setAttribute("aria-expanded", "false");
    if (langMenu) langMenu.hidden = true;
    if (langBtn) langBtn.setAttribute("aria-expanded", "false");
  }
  if (menuBtn && megaEl) {
    menuBtn.addEventListener("click", function (e) {
      e.stopPropagation();
      var willOpen = megaEl.hidden;
      closeMenus();
      megaEl.hidden = !willOpen;
      menuBtn.setAttribute("aria-expanded", willOpen ? "true" : "false");
    });
  }
  if (langBtn && langMenu) {
    langBtn.addEventListener("click", function (e) {
      e.stopPropagation();
      var willOpen = langMenu.hidden;
      closeMenus();
      langMenu.hidden = !willOpen;
      langBtn.setAttribute("aria-expanded", willOpen ? "true" : "false");
    });
  }
  document.addEventListener("click", function (e) {
    if (megaEl && !megaEl.hidden && !megaEl.contains(e.target) && menuBtn && !menuBtn.contains(e.target)) closeMenus();
    if (langMenu && !langMenu.hidden && !langMenu.contains(e.target) && langBtn && !langBtn.contains(e.target)) closeMenus();
  });
  document.addEventListener("keydown", function (e) { if (e.key === "Escape") closeMenus(); });

  /* ---------- hotel search in the mega menu ---------- */
  var hotelForm = $("[data-hotel-form]"), megaHotel = $("#megaHotel"), hotelMsg = $(".mega-hotel-msg");
  if (hotelForm && megaHotel) {
    hotelForm.addEventListener("submit", function (e) {
      e.preventDefault();
      var v = (megaHotel.value || "").trim();
      if (!v) { megaHotel.focus(); return; }
      try { localStorage.setItem("ss_hotel_v1", v); } catch (err) {}
      if (hotelMsg) {
        hotelMsg.hidden = false;
        hotelMsg.textContent = (L.hotel_saved || "Saved: we will use {h} as your pickup point at checkout.").replace("{h}", v);
      }
    });
  }

  /* ---------- header search + hub filter ---------- */
  $$("[data-search-open]").forEach(function (b) {
    b.addEventListener("click", function () {
      var q = $("#q");
      if (q) { q.scrollIntoView({ behavior: "smooth", block: "center" }); q.focus(); return; }
      var home = document.querySelector('a.brand');
      if (home) window.location.href = home.getAttribute("href");
    });
  });
  var q = $("#q");
  var grid = $(".grid");
  if (grid) {
    var cardsAll = $$(".card", grid);
    var activeCat = "";
    var applyFilters = function () {
      var v = (q && q.value ? q.value.trim().toLowerCase() : "");
      cardsAll.forEach(function (c) {
        var eyebrow = c.querySelector(".eyebrow");
        var cat = eyebrow ? eyebrow.textContent.trim() : "";
        var okCat = !activeCat || cat === activeCat || c.textContent.indexOf(activeCat) > -1;
        var okQ = !v || c.textContent.toLowerCase().indexOf(v) > -1;
        c.style.display = okCat && okQ ? "" : "none";
      });
    };
    if (q) q.addEventListener("input", applyFilters);
    var searchForm = $(".search-big");
    if (searchForm) searchForm.addEventListener("submit", function (e) { e.preventDefault(); applyFilters(); grid.scrollIntoView({ behavior: "smooth", block: "start" }); });
    $$("[data-filter]").forEach(function (chip) {
      chip.addEventListener("click", function () {
        var cat = chip.getAttribute("data-filter") || "";
        activeCat = activeCat === cat ? "" : cat;
        $$("[data-filter]").forEach(function (c2) { c2.classList.toggle("on", c2.getAttribute("data-filter") === activeCat && !!activeCat); });
        applyFilters();
      });
    });
    var allBtn = $("[data-filter-all]");
    if (allBtn) allBtn.addEventListener("click", function () {
      activeCat = ""; if (q) q.value = "";
      $$("[data-filter]").forEach(function (c2) { c2.classList.remove("on"); });
      applyFilters();
    });
    var qcat = new URLSearchParams(location.search).get("cat");
    if (qcat) {
      activeCat = qcat;
      $$("[data-filter]").forEach(function (c2) { c2.classList.toggle("on", c2.getAttribute("data-filter") === qcat); });
      applyFilters();
    }
    var sortBtn = $("[data-sort]"), sorted = false;
    if (sortBtn) sortBtn.addEventListener("click", function () {
      sorted = !sorted;
      var list = cardsAll.slice();
      if (sorted) list.sort(function (a, b) {
        var t = function (x) { var h = x.querySelector("h3"); return (h ? h.textContent : x.textContent).trim().toLowerCase(); };
        return t(a).localeCompare(t(b));
      });
      list.forEach(function (c) { grid.appendChild(c); });
      sortBtn.classList.toggle("on", sorted);
      applyFilters();
    });
  }

  /* ---------- hotel later ---------- */
  var later = $("#hotelLater"), hotelInput = $("#hotel");
  if (later && hotelInput) {
    later.addEventListener("change", function () {
      hotelInput.disabled = later.checked;
      if (later.checked) hotelInput.value = "";
    });
  }

  /* ---------- trip page tabs ---------- */
  $$("[data-tab]").forEach(function (b) {
    b.addEventListener("click", function () {
      var target = document.getElementById(b.getAttribute("data-tab"));
      $$("[data-tab]").forEach(function (x) { x.classList.toggle("on", x === b); });
      if (target) target.scrollIntoView({ behavior: "smooth", block: "start" });
    });
  });

  /* ---------- trip page ---------- */
  var trip = SS.trip;
  if (trip) {
    var state = { date: null, option: null, adults: 0, children: 0, infants: 0 };
    var cal = $("#cal");
    var month = new Date(); month.setDate(1);
    var months = isRTL ? ["يناير","فبراير","مارس","أبريل","مايو","يونيو","يوليو","أغسطس","سبتمبر","أكتوبر","نوفمبر","ديسمبر"]
                       : ["January","February","March","April","May","June","July","August","September","October","November","December"];
    var dows = isRTL ? ["أح","اث","ثل","أر","خم","جم","سب"] : ["Su","Mo","Tu","We","Th","Fr","Sa"];

    function renderCal() {
      var y = month.getFullYear(), m = month.getMonth();
      var first = new Date(y, m, 1).getDay(), days = new Date(y, m + 1, 0).getDate();
      var today = new Date(); today.setHours(0, 0, 0, 0);
      var html = '<div class="cal-head"><button type="button" data-m="-1">&lsaquo;</button><span>' + months[m] + " " + y + '</span><button type="button" data-m="1">&rsaquo;</button></div><div class="cal-grid">';
      dows.forEach(function (d) { html += '<div class="cal-dow">' + d + "</div>"; });
      for (var i = 0; i < first; i++) html += "<div></div>";
      for (var d = 1; d <= days; d++) {
        var dt = new Date(y, m, d), iso = y + "-" + String(m + 1).padStart(2, "0") + "-" + String(d).padStart(2, "0");
        var past = dt < today;
        html += '<button type="button" class="cal-day' + (state.date === iso ? " sel" : "") + '" data-d="' + iso + '"' + (past ? " disabled" : "") + ">" + d +
          "<small>" + (trip.price_from ? "$" + trip.price_from : "") + "</small></button>";
      }
      cal.innerHTML = html + "</div>";
      $$(".cal-head button", cal).forEach(function (b) {
        b.addEventListener("click", function () { month.setMonth(month.getMonth() + Number(b.dataset.m)); renderCal(); });
      });
      $$(".cal-day", cal).forEach(function (b) {
        b.addEventListener("click", function () {
          state.date = b.dataset.d; renderCal();
          var a = $("#avail");
          a.hidden = false;
          a.textContent = (L.available || "Great news - {d} is available!").replace("{d}", fmtDate(state.date));
          setState(state.option ? "c" : "b");
          if (!state.option) { var o = $(".opt input"); if (o) o.focus(); }
        });
      });
    }
    renderCal();

    function total() {
      if (trip.price_from == null) return null;
      var heads = state.adults + state.children * 0.5;
      return Math.round(heads * trip.price_from * 100) / 100;
    }
    function guestsText() {
      var parts = [];
      if (state.adults) parts.push(state.adults + " " + (L.adults || "adults"));
      if (state.children) parts.push(state.children + " " + (L.children || "children"));
      if (state.infants) parts.push(state.infants + " " + (L.infants || "infants"));
      return parts.join(" · ") || (L.guests || "Guests");
    }
    function setState(s) {
      $$(".bc-state").forEach(function (el) { el.hidden = el.dataset.state !== s; });
      if (s === "c") {
        $("[data-bc-pp]").textContent = money(trip.price_from);
        $("[data-bc-total]").textContent = money(total());
        $("[data-bc-guests]").textContent = guestsText();
        $("[data-bc-opt]").textContent = state.option === "private" ? (isRTL ? "رحلة خاصة" : "Private trip") : (isRTL ? "مجموعة مشتركة" : "Shared group");
        $("[data-bc-detail]").textContent = (L.price_details || "Price details") + ": " + (state.adults || 0) + " x " + money(trip.price_from);
      }
    }
    $$("[data-opt]").forEach(function (r) {
      r.addEventListener("change", function () { state.option = r.value; if (state.date) setState("c"); else setState("b"); });
    });
    $$("[data-g]").forEach(function (b) {
      b.addEventListener("click", function () {
        var k = b.dataset.k, d = Number(b.dataset.g);
        state[k] = Math.max(0, (state[k] || 0) + d);
        if (k !== "infants" && state[k] === 0 && (state.adults + state.children) === 0) { /* keep zero */ }
        $$('[data-n="' + k + '"]').forEach(function (n) { n.textContent = state[k]; });
        if (state.option && state.date) setState("c");
      });
    });
    $$("[data-go]").forEach(function (b) {
      b.addEventListener("click", function () {
        var go = b.dataset.go;
        if (go === "date") { $("#dateblock").scrollIntoView({ behavior: "smooth", block: "center" }); return; }
        if (go === "option") { $(".options").scrollIntoView({ behavior: "smooth", block: "start" }); return; }
        if (!state.date) { $("#dateblock").scrollIntoView({ behavior: "smooth", block: "center" }); return; }
        if (!state.option) { $(".options").scrollIntoView({ behavior: "smooth", block: "start" }); return; }
        if (!state.adults) { $(".guests").scrollIntoView({ behavior: "smooth", block: "center" }); return; }
        var c = readCart();
        c.push({ slug: trip.slug, name: trip["name_" + SS.lang], date: state.date, option: state.option,
                 adults: state.adults, children: state.children, infants: state.infants,
                 price: trip.price_from, currency: "USD" });
        writeCart(c);
        setState("d");
        var t = $(".tabs"); if (t) t.scrollIntoView({ behavior: "smooth", block: "start" });
        window.location.href = window.location.pathname.replace(/trips\/[^/]+$/, "cart.html");
      });
    });
  }

  /* ---------- cart ---------- */
  var cartList = $("#cartList");
  if (cartList) {
    function paintCart() {
      var c = readCart();
      if (!c.length) {
        cartList.innerHTML = '<div class="panel"><p>' + (L.cart_empty || "Your cart is empty.") + '</p><a class="btn-primary" href="index.html">' + (L.cart_empty_cta || "Browse trips") + "</a></div>";
        $("#cartTotal").textContent = money(null);
        return;
      }
      cartList.innerHTML = c.map(function (i, n) {
        var t = i.price == null ? null : i.price * (i.adults + i.children * 0.5);
        return '<div class="line"><div class="ph" style="aspect-ratio:3/2">photo</div><div><div class="line-t">' + i.name + '</div><div class="line-m">' +
          (L.date || "Date") + ": " + fmtDate(i.date) + " · " + (L.option || "Option") + ": " + i.option + " · " +
          (L.guests_l || "Guests") + ": " + guestsLine(i) +
          '</div><button class="line-x" data-rm="' + n + '">' + (L.remove || "Remove") + "</button></div><div class=\"line-p\">" + money(t) + "</div></div>";
      }).join("");
      var sum = c.reduce(function (a, i) { return a + (i.price == null ? 0 : i.price * (i.adults + i.children * 0.5)); }, 0);
      var anyNull = c.some(function (i) { return i.price == null; });
      $("#cartTotal").textContent = anyNull && !sum ? money(null) : "$" + sum.toFixed(2);
      $$("[data-rm]").forEach(function (b) {
        b.addEventListener("click", function () { var c2 = readCart(); c2.splice(Number(b.dataset.rm), 1); writeCart(c2); paintCart(); });
      });
    }
    paintCart();
  }

  /* ---------- checkout ---------- */
  var guestForm = $("#guestForm");
  if (guestForm) {
    var items = readCart();
    var coItems = $("#coItems");
    coItems.innerHTML = items.map(function (i) {
      return '<div class="line-m" style="margin-bottom:6px"><b>' + i.name + "</b><br>" + fmtDate(i.date) + " · " + (i.option === "private" ? (isRTL ? "رحلة خاصة" : "Private trip") : (isRTL ? "مجموعة مشتركة" : "Shared group")) + " · " + guestsLine(i) + "</div>";
    }).join("");
    var sum = items.reduce(function (a, i) { return a + (i.price == null ? 0 : i.price * (i.adults + i.children * 0.5)); }, 0);
    $("#coTotal").textContent = items.some(function (i) { return i.price == null; }) && !sum ? money(null) : "$" + sum.toFixed(2);
    $$("[data-pay]").forEach(function (r) {
      r.addEventListener("change", function () { $("#wallets").hidden = r.value !== "wallet" || !r.checked; });
    });
    $("#confirmBtn").addEventListener("click", function () {
      var f = guestForm;
      var pay = (f.querySelector("[data-pay]:checked") || {}).value;
      var hf = f.querySelector('[name="hotel"]');
      if (hf && !hf.value) { try { var hv = localStorage.getItem("ss_hotel_v1"); if (hv) hf.value = hv; } catch (err) {} }
      var first = f.querySelector('[name="first"]'), last = f.querySelector('[name="last"]');
      if (!first.value.trim() || !last.value.trim()) { first.focus(); first.style.borderColor = "#b91c1c"; return; }
      if (!pay) { $$(".pay")[0].scrollIntoView({ behavior: "smooth", block: "center" }); return; }
      if (!$("#terms").checked) { $("#terms").focus(); return; }
      var booking = {
        reference: ref(), created_at: new Date().toISOString(),
        items: items, total: sum, currency: "USD",
        customer: { first: first.value.trim(), last: last.value.trim(),
          phone: f.querySelector('[name="phone"]').value.trim(),
          email: f.querySelector('[name="email"]').value.trim(),
          hotel: f.querySelector('[name="hotel"]').value.trim(),
          room: f.querySelector('[name="room"]').value.trim(),
          notes: f.querySelector('[name="notes"]').value.trim() },
        payment_method: pay, payment_state: "unpaid", payment_note: "", paid_at: null,
        status: "requested", language: SS.lang
      };
      SSStore.save(booking);
      localStorage.removeItem(CART_KEY);
      window.location.href = "confirmed.html?ref=" + encodeURIComponent(booking.reference);
    });
  }

  /* ---------- confirmation ---------- */
  var refEl = $("#ref");
  if (refEl) {
    var r = new URLSearchParams(location.search).get("ref") || "";
    var b = SSStore.find(r);
    refEl.textContent = r || "SS------";
    var lines = [];
    if (b) {
      b.items.forEach(function (i) { lines.push("• " + i.name + " — " + fmtDate(i.date) + " — " + guestsLine(i)); });
      lines.push((L.pay_method || "Payment") + ": " + (b.payment_method === "cash" ? (L.pay_cash || "Cash on arrival") : (L.pay_wallet || "Mobile wallet")));
      lines.push((L.total || "Total") + ": " + (b.total ? "$" + b.total.toFixed(2) : (L.price_request || "Price on request")));
    }
    var msg = (SS.brand || "Sharm Secrets") + " — " + (L.ref_l || "Booking reference") + ": " + r + "\n" + lines.join("\n");
    $("#waBtn").href = "https://wa.me/" + SS.whatsapp + "?text=" + encodeURIComponent(msg);
    $("#viewBtn").href = "lookup.html?ref=" + encodeURIComponent(r);
  }

  /* ---------- lookup ---------- */
  var lf = $("#lookupForm");
  if (lf) {
    var input = $("#refInput"), msgEl = $("#lookupMsg"), res = $("#lookupResult");
    var pre = new URLSearchParams(location.search).get("ref");
    if (pre) { input.value = pre; }
    function show(text, bad) {
      msgEl.hidden = false; msgEl.textContent = text;
      msgEl.style.color = bad ? "#b91c1c" : "#065f46";
    }
    function run() {
      var v = input.value.trim().toUpperCase();
      res.innerHTML = "";
      if (!/^SS-[2-9A-HJ-NP-Z]{6}$/.test(v)) { show(L.lookup_bad || "That does not look like a booking reference.", true); return; }
      var b = SSStore.find(v);
      if (!b) {
        show(L.lookup_none || "We could not find a booking with that reference.", true);
        res.innerHTML = '<div class="panel"><a class="btn-primary" href="https://wa.me/' + SS.whatsapp + "?text=" + encodeURIComponent(v) + '">' + (L.contact_wa || "Message us on WhatsApp") + "</a></div>";
        return;
      }
      msgEl.hidden = true;
      res.innerHTML = '<div class="panel"><p class="bc-lbl">' + (L.ref_l || "Booking reference") + "</p><p class=\"ref\">" + b.reference + "</p>" +
        b.items.map(function (i) {
          return "<p><b>" + i.name + "</b><br>" + fmtDate(i.date) + " · " + (i.option === "private" ? (isRTL ? "رحلة خاصة" : "Private trip") : (isRTL ? "مجموعة مشتركة" : "Shared group")) + " · " + guestsLine(i) + "</p>";
        }).join("") +
        "<p>" + (L.pay_method || "Payment") + ": " + (b.payment_method === "cash" ? (L.pay_cash || "Cash on arrival") : (L.pay_wallet || "Mobile wallet")) + "</p>" +
        "<p>" + (L.pay_state || "Payment status") + ": " + (b.payment_state === "paid" ? (L.paid || "Confirmed") : (L.unpaid || "Waiting for confirmation")) + "</p>" +
        "<p>" + (L.total || "Total") + ": " + (b.total ? "$" + b.total.toFixed(2) : (L.price_request || "Price on request")) + "</p>" +
        '<a class="btn-primary" href="https://wa.me/' + SS.whatsapp + "?text=" + encodeURIComponent(b.reference) + '">' + (L.contact_wa || "Message us on WhatsApp") + "</a></div>";
    }
    lf.addEventListener("submit", function (e) { e.preventDefault(); run(); });
    if (pre) run();
  }

  paintCount();
})();
