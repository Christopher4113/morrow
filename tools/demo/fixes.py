"""Take 1: the three problems found in the live form, shown fixed in the rebuilt copy."""

URL = "http://localhost:5173/apply"
SIZE = "1280x720@1.5"
THEME = "light"
ZOOM = {"scale": 1.8, "caption_style": {"background": "#0f211bff", "font": "C:/Windows/Fonts/seguisb.ttf"}}

STEP = "[...document.querySelectorAll('nav li > *')].find(e => e.textContent.includes('%s'))"

BEATS = [
    ("steps", "__demo.caption('1. Sidebar steps did nothing when clicked', 'On the live form they look clickable, but nothing happens'); __demo.zoom('nav[aria-label=\"Application steps\"] ol', {scale: 1.7})", 3.0),
    ("steps-click", f"await __demo.click({STEP % 'Business address'})", 0.3),
    ("steps-fixed", "__demo.zoomOut(); await __demo.waitFor('main [role=status] p'); __demo.caption('Fixed: every step now responds', 'Locked steps look locked and say what is missing'); await __demo.sleep(900); __demo.zoom('main [role=status] p', {scale: 1.6})", 2.8),
    ("pick", "__demo.zoomOut(); __demo.caption(null); await __demo.sleep(500); await __demo.click('[aria-label=\"D&O\"]'); await __demo.sleep(300); await __demo.click(" + STEP % "Business address" + "); await __demo.waitFor('fieldset')", 0.6),
    ("address", "__demo.caption('2. Two identical address blocks, both unlabeled', 'On the live form, filling in the first gives errors on the second'); await __demo.sleep(500); __demo.zoom('fieldset legend', {scale: 1.7})", 3.4),
    ("address-fixed", "__demo.zoomOut(); __demo.caption('Fixed: one clearly labeled address', 'The mailing address appears only if it is different'); await __demo.scroll(330); await __demo.click('[name=mailingDiffers]'); await __demo.scroll(230); __demo.zoom(document.querySelectorAll('fieldset legend')[1], {scale: 1.5})", 2.8),
    ("back", "__demo.zoomOut(); await __demo.scroll(-scrollY); __demo.caption('3. \"Back to portal\" vanished', 'On the live form, it is missing if you open the page directly'); await __demo.sleep(300); __demo.zoom('header a', {scale: 1.8}); await __demo.to('header a')", 2.8),
    ("back-fixed", "__demo.caption('Fixed: if you are signed in, it is there', 'However you got to the page')", 2.4),
    ("back-click", "__demo.zoomOut(); await __demo.sleep(300); await __demo.click('header a'); await __demo.waitFor('#continue')", 1.2),
    ("end", "", 0.3),
]
