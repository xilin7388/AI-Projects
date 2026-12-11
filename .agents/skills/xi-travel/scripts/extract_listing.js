/**
 * /xi-travel v2.0 Airbnb DOM extraction helpers.
 * Intended for read-only evaluation inside a browser subagent on Airbnb
 * search result pages and individual listing pages.
 * Never clicks Reserve, messages hosts, or submits payment details.
 */

function extractAirbnbSearchCards() {
  const cards = Array.from(
    document.querySelectorAll('[itemprop="itemListElement"], [data-testid="card-container"]')
  );
  const seen = new Set();
  const results = [];

  for (const card of cards) {
    const link = card.querySelector('a[href*="/rooms/"]');
    if (!link) continue;
    const href = link.getAttribute("href") || "";
    const m = href.match(/\/rooms\/(\d+)/);
    if (!m) continue;
    const roomId = m[1];
    if (seen.has(roomId)) continue;
    seen.add(roomId);

    const text = (card.innerText || "").replace(/\s+/g, " ").trim();
    results.push({
      room_id: roomId,
      href: href.startsWith("http") ? href : `https://www.airbnb.com${href}`,
      card_text: text.slice(0, 500),
    });
  }
  return results;
}

function extractAirbnbListingDetails(bbox) {
  const cleanTitle = (s) => (s || "").replace(/[\/|]/g, "-").replace(/\s+/g, " ").trim();

  const h1 = document.querySelector("h1");
  const title = cleanTitle(h1 ? h1.innerText : document.title);

  // Room ID from URL
  const urlMatch = window.location.pathname.match(/\/rooms\/(\d+)/);
  const roomId = urlMatch ? urlMatch[1] : null;

  const bodyText = document.body.innerText || "";

  // Overview line: e.g. "8 guests · 3 bedrooms · 5 beds · 2.5 baths"
  let airbnbMaxGuests = null;
  let bedrooms = null;
  let airbnbBedsCount = null;
  let bathrooms = null;
  const overviewMatch = bodyText.match(
    /(\d+)\+?\s+guests?\s*[·•]\s*(\d+|Studio)\s*(?:bedrooms?)?\s*[·•]\s*(\d+)\s+beds?\s*[·•]\s*(\d+(?:\.\d+)?)\s+(?:shared\s+|private\s+|half-)?baths?/i
  );
  if (overviewMatch) {
    airbnbMaxGuests = parseInt(overviewMatch[1], 10);
    bedrooms = overviewMatch[2].toLowerCase() === "studio" ? 0 : parseInt(overviewMatch[2], 10);
    airbnbBedsCount = parseInt(overviewMatch[3], 10);
    bathrooms = parseFloat(overviewMatch[4]);
  } else {
    const gM = bodyText.match(/(\d+)\+?\s+guests?/i);
    const brM = bodyText.match(/(\d+)\s+bedrooms?/i);
    const bdM = bodyText.match(/(\d+)\s+beds?/i);
    const baM = bodyText.match(/(\d+(?:\.\d+)?)\s+(?:shared\s+|private\s+)?baths?/i);
    if (gM) airbnbMaxGuests = parseInt(gM[1], 10);
    if (brM) bedrooms = parseInt(brM[1], 10);
    if (bdM) airbnbBedsCount = parseInt(bdM[1], 10);
    if (baM) bathrooms = parseFloat(baM[1]);
  }
  if (bathrooms === null) {
    const rawHtml = document.documentElement.innerHTML || "";
    const jsonBa =
      rawHtml.match(/"bathroomLabel"\s*:\s*"(\d+(?:\.\d+)?)\s*(?:private\s+|shared\s+)?baths?/i) ||
      rawHtml.match(/"bathrooms"\s*:\s*(\d+(?:\.\d+)?)/i);
    if (jsonBa) {
      bathrooms = parseFloat(jsonBa[1]);
    } else if (/\bhalf[- ]bath\b/i.test(bodyText)) {
      bathrooms = 0.5;
    }
  }

  // Sleeping arrangements section (room-by-room)
  const sleepSection =
    document.querySelector('[data-section-id="SLEEPING_ARRANGEMENT_WITH_IMAGES"]') ||
    document.querySelector('[data-section-id="SLEEPING_ARRANGEMENT_DEFAULT"]');
  let sleepText = sleepSection ? sleepSection.innerText.replace(/\s+/g, " ").trim() : "";
  if (!sleepText) {
    const idx = bodyText.indexOf("Where you'll sleep");
    if (idx !== -1) {
      sleepText = bodyText.slice(idx, idx + 1000).replace(/\s+/g, " ").trim();
    }
  }

  // Exact rating + review count (ignore "Guest favorite" badges as ratings)
  let rating = "New / Unrated";
  const ratingMatch =
    bodyText.match(/(\d\.\d{1,2})\s*[·•]\s*(\d+)\s+reviews?/i) ||
    bodyText.match(/Rated\s+(\d\.\d{1,2})\s+out of 5 from\s+(\d+)\s+reviews?/i);
  if (ratingMatch) {
    rating = `${ratingMatch[1]} (${ratingMatch[2]})`;
  }

  // Host badges
  const hostBadges = [];
  if (/\bGuest favorite\b/i.test(bodyText)) hostBadges.push("Guest favorite");
  if (/\bSuperhost\b/i.test(bodyText)) hostBadges.push("Superhost");

  // Reserve panel / checkout total + cancellation text
  const reservePanel =
    document.querySelector('[data-section-id="BOOK_IT_SIDEBAR"]') ||
    document.querySelector('[data-plugin-in-point-id="BOOK_IT_SIDEBAR"]');
  const reserveText = reservePanel
    ? reservePanel.innerText.replace(/\s+/g, " ").trim().slice(0, 900)
    : "";
  const payZeroToday = /Pay\s*\$0\s*today/i.test(reserveText);

  let cancellationText = "";
  const cancelMatch = reserveText.match(
    /(Free cancellation[^.]*|Non-refundable[^.]*|Cancel before[^.]*)/i
  );
  if (cancelMatch) {
    cancellationText = cancelMatch[1].trim();
  }

  // Amenities section snippet
  const amenitiesSection =
    document.querySelector('[data-section-id="AMENITIES_DEFAULT"]') ||
    document.querySelector('[data-plugin-in-point-id="AMENITIES_DEFAULT"]');
  let amenitiesText = amenitiesSection
    ? amenitiesSection.innerText.replace(/\s+/g, " ").trim().slice(0, 900)
    : "";
  if (!amenitiesText) {
    const aIdx = bodyText.indexOf("What this place offers");
    if (aIdx !== -1) {
      amenitiesText = bodyText.slice(aIdx, aIdx + 900).replace(/\s+/g, " ").trim();
    }
  }

  // Approximate GPS coordinate from embedded page scripts/JSON
  let lat = null;
  let lng = null;
  const html = document.documentElement.innerHTML || "";
  const coordRegex = /"(?:lat|latitude)":(-?\d+\.\d+),"(?:lng|longitude)":(-?\d+\.\d+)/g;
  let match;
  while ((match = coordRegex.exec(html)) !== null) {
    const candLat = parseFloat(match[1]);
    const candLng = parseFloat(match[2]);
    if (
      !bbox ||
      (candLat >= bbox.sw_lat &&
        candLat <= bbox.ne_lat &&
        candLng >= bbox.sw_lng &&
        candLng <= bbox.ne_lng)
    ) {
      lat = Number(candLat.toFixed(5));
      lng = Number(candLng.toFixed(5));
      break;
    }
  }

  return {
    room_id: roomId,
    url: window.location.href,
    title,
    rating,
    host_badges: hostBadges,
    airbnb_max_guests: airbnbMaxGuests,
    bedrooms,
    airbnb_beds_count: airbnbBedsCount,
    bathrooms,
    sleep_text: sleepText,
    amenities_text: amenitiesText,
    cancellation: cancellationText,
    pay_zero_today: payZeroToday,
    reserve_text: reserveText,
    lat,
    lng,
  };
}
