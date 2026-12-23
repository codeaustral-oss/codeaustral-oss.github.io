(function () {
  "use strict";

  var searchSection = document.getElementById("catalog-search-section");
  var form = document.getElementById("catalog-search-form");
  var input = document.getElementById("catalog-search");
  var clearBtn = document.getElementById("catalog-search-clear");
  var resetBtn = document.getElementById("catalog-search-reset");
  var statusEl = document.getElementById("catalog-search-status");
  var emptyEl = document.getElementById("catalog-search-empty");
  var emptyTitleEl = document.getElementById("catalog-search-empty-title");

  if (!searchSection || !form || !input || !statusEl || !emptyEl || !emptyTitleEl) {
    return;
  }

  var sectionConfigs = [
    { id: "tools", singular: "tool", plural: "tools" },
    { id: "datasets", singular: "dataset", plural: "datasets" },
    { id: "work", singular: "repository", plural: "repositories" },
  ];

  function normalizeText(value) {
    return value
      .toLowerCase()
      .normalize("NFD")
      .replace(/[\u0300-\u036f]/g, "")
      .replace(/[^a-z0-9]+/g, " ")
      .trim();
  }

  var sections = sectionConfigs
    .map(function (cfg) {
      var el = document.getElementById(cfg.id);
      if (!el) {
        return null;
      }
      var cards = Array.prototype.slice
        .call(el.querySelectorAll(".repo-card"))
        .map(function (card) {
          var raw = (card.textContent || "") + " " + (card.getAttribute("href") || "");
          var norm = normalizeText(raw);
          return {
            el: card,
            norm: norm,
            compact: norm.replace(/ /g, ""),
          };
        });
      return {
        el: el,
        singular: cfg.singular,
        plural: cfg.plural,
        cards: cards,
      };
    })
    .filter(Boolean);

  var totalItems = sections.reduce(function (sum, sec) {
    return sum + sec.cards.length;
  }, 0);

  function formatBreakdown(counts) {
    return counts
      .filter(function (entry) {
        return entry.count > 0;
      })
      .map(function (entry) {
        return entry.count + " " + (entry.count === 1 ? entry.singular : entry.plural);
      })
      .join(", ");
  }

  function applyFilter() {
    var trimmed = input.value.trim();
    var queryNorm = normalizeText(trimmed);
    var tokens = queryNorm ? queryNorm.split(" ") : [];
    var compactQuery = queryNorm.replace(/ /g, "");
    var isFiltering = trimmed.length > 0;

    var visibleTotal = 0;
    var counts = [];

    sections.forEach(function (sec) {
      var sectionVisible = 0;
      sec.cards.forEach(function (card) {
        var matched =
          !isFiltering ||
          (tokens.length > 0 &&
            (tokens.every(function (token) {
              return card.norm.indexOf(token) !== -1;
            }) ||
              (compactQuery.length >= 2 && card.compact.indexOf(compactQuery) !== -1)));
        card.el.hidden = !matched;
        if (matched) {
          sectionVisible += 1;
        }
      });

      sec.el.hidden = isFiltering && sectionVisible === 0;
      visibleTotal += sectionVisible;
      counts.push({
        count: sectionVisible,
        singular: sec.singular,
        plural: sec.plural,
      });
    });

    if (clearBtn) {
      clearBtn.hidden = !isFiltering;
    }

    if (!isFiltering) {
      emptyEl.hidden = true;
      statusEl.textContent =
        "Showing all " + totalItems + " items (" + formatBreakdown(counts) + ").";
      return;
    }

    if (visibleTotal === 0) {
      emptyTitleEl.textContent = "No matching items for \u201c" + trimmed + "\u201d.";
      emptyEl.hidden = false;
      statusEl.textContent = "No matches for \u201c" + trimmed + "\u201d.";
      return;
    }

    emptyEl.hidden = true;
    statusEl.textContent =
      visibleTotal +
      " " +
      (visibleTotal === 1 ? "match" : "matches") +
      " for \u201c" +
      trimmed +
      "\u201d (" +
      formatBreakdown(counts) +
      ").";
  }

  function clearAndFocus() {
    input.value = "";
    applyFilter();
    input.focus();
  }

  function focusFirstVisibleCard() {
    var firstVisible = document.querySelector(".repo-card:not([hidden])");
    if (firstVisible) {
      firstVisible.focus();
    }
  }

  function isEditableTarget(target) {
    if (!target || !target.tagName) {
      return false;
    }
    var tag = target.tagName.toUpperCase();
    return (
      tag === "INPUT" ||
      tag === "TEXTAREA" ||
      tag === "SELECT" ||
      target.isContentEditable === true
    );
  }

  input.addEventListener("input", applyFilter);
  input.addEventListener("search", applyFilter);

  input.addEventListener("keydown", function (event) {
    if (event.key === "Escape" && input.value.length > 0) {
      event.preventDefault();
      clearAndFocus();
    }
  });

  form.addEventListener("submit", function (event) {
    event.preventDefault();
    applyFilter();
    focusFirstVisibleCard();
  });

  if (clearBtn) {
    clearBtn.addEventListener("click", clearAndFocus);
  }

  if (resetBtn) {
    resetBtn.addEventListener("click", clearAndFocus);
  }

  document.addEventListener("keydown", function (event) {
    if (
      event.key === "/" &&
      !event.ctrlKey &&
      !event.metaKey &&
      !event.altKey &&
      !isEditableTarget(event.target)
    ) {
      event.preventDefault();
      input.focus();
      input.select();
    }
  });

  searchSection.hidden = false;
  applyFilter();
})();
