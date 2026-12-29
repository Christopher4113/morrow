"""Take 2: the contract check, with the AI reader."""

URL = "http://localhost:5173/contracts"
SIZE = "1280x720@1.5"
THEME = "light"
ZOOM = {"scale": 1.8, "caption_style": {"background": "#0f211bff", "font": "C:/Windows/Fonts/seguisb.ttf"}}

CARD = "document.querySelector('article[aria-label=\"%s\"]')"
BUTTON = "[...document.querySelectorAll('button')].find(b => b.textContent.trim().startsWith('%s'))"
# Smoothly brings an element to `top` pixels from the top of the window.
SEE = "await __demo.scroll((%s).getBoundingClientRect().top - %d);"
UMBRELLA = CARD % "Umbrella/excess, each occurrence"
PRIMARY = CARD % "General liability, each occurrence"

BEATS = [
    ("open", "__demo.caption('A client has a contract to sign', 'Does their insurance meet what it asks for?')", 2.8),
    ("sample", "__demo.caption('Drop in a PDF, paste the text, or try a sample'); await __demo.scroll(330); await __demo.click(" + BUTTON % "Plumbing subcontract" + ")", 0.3),
    ("text", "__demo.zoom('#contract', {scale: 1.3})", 2.4),
    ("check", "__demo.zoomOut(); __demo.caption(null); await __demo.sleep(500); await __demo.click(" + BUTTON % "Check contract" + "); await __demo.waitFor('article', 60000); await __demo.scroll(-scrollY)", 0.5),
    ("result", "__demo.caption('A first pass, in seconds', '5 terms met, 4 gaps, 2 for an advisor'); __demo.zoom('main dl', {scale: 1.35})", 3.4),
    ("gap", "__demo.zoomOut(); __demo.caption('Every requirement, next to the actual policy', 'Asks for $5M umbrella. The client has $2M.'); " + SEE % (UMBRELLA, 230) + f" __demo.zoom({UMBRELLA}, {{scale: 1.8}})", 3.2),
    ("quote", f"await __demo.click([...{UMBRELLA}.querySelectorAll('button')][0]); await __demo.waitFor('mark'); __demo.zoomOut(); __demo.caption('Every finding points to the exact words', 'If the quote is not in the contract, it is held back'); await __demo.sleep(700); __demo.zoom('mark', {{scale: 1.8}})", 3.2),
    ("advisor", "__demo.zoomOut(); __demo.caption('Anything uncertain goes to a person', 'The umbrella might cover this. An advisor decides.'); " + SEE % (PRIMARY, 230) + f" __demo.zoom({PRIMARY}, {{scale: 1.8}})", 3.6),
    ("correct", f"__demo.caption('Advisors can correct it', 'Each correction is saved as a test case'); await __demo.click({PRIMARY}.querySelector('[role=combobox]')); await __demo.waitFor('[role=option]'); await __demo.sleep(500); const option = document.querySelectorAll('[role=option]')[1]; await __demo.to(option); await __demo.tap(); __demo.key('Enter', option); __demo.zoomOut(); await __demo.waitFor('[data-sonner-toast]')", 2.2),
    ("email", "__demo.caption('The request to the carrier is already drafted', 'Nothing is sent without a person'); " + SEE % ("document.querySelector('#email')", 90) + " __demo.zoom('pre', {scale: 1.35})", 3.6),
    ("end", "__demo.zoomOut(); __demo.caption(null)", 1.0),
]
