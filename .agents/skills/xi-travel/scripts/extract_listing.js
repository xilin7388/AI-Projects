/**
 * /xi-travel Airbnb DOM extraction helpers.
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

  // Sleeping arrangements section
  const sleepSection =
    document.querySelector('[data-section-id="SLEEPING_ARRANGEMENT_WITH_IMAGES"]') ||
    document.querySelector('[data-section-id="SLEEPING_ARRANGEMENT_DEFAULT"]');
  let sleepText = sleepSection ? sleepSection.innerText.replace(/\s+/g, " ").trim() : "";
  if (!sleepText) {
    const bodyText = document.body.innerText || "";
    const idx = bodyText.indexOf("Where you'll sleep");
    if (idx !== -1) {
      sleepText = bodyText.slice(idx, idx + 800).replace(/\s+/g, " ").trim();
    }
  }

  // Exact rating + review count (ignore "Guest favorite" marketing badges)
  const bodyText = document.body.innerText || "";
  let rating = "New / Unrated";
  const ratingMatch =
    bodyText.match(/(\d\.\d{1,2})\s*[·•]\s*(\d+)\s+reviews?/i) ||
    bodyText.match(/Rated\s+(\d\.\d{1,2})\s+out of 5 from\s+(\d+)\s+reviews?/i);
  if (ratingMatch) {
    rating = `${ratingMatch[1]} (${ratingMatch[2]})`;
  }

  // Reserve panel / checkout total text
  const reservePanel =
    document.querySelector('[data-section-id="BOOK_IT_SIDEBAR"]') ||
    document.querySelector('[data-plugin-in-point-id="BOOK_IT_SIDEBAR"]');
  const reserveText = reservePanel
    ? reservePanel.innerText.replace(/\s+/g, " ").trim().slice(0, 800)
    : "";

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
    sleep_text: sleepText,
    reserve_text: reserveText,
    lat,
    lng,
  };
}
