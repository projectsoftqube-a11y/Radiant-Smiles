"""
Blog posts: convert the 10 kept posts from the old site's mirror (Radiant Smiles Old Site Backup,
a copy of the live site taken 2026-10-06) into src/content/pages/blog/posts.ts.

Kept as published: the wording, the order and the inline links (old /services/ links are pointed
at the new pages; the broken tel: link is fixed). Cleaned up: inline styles, hard line breaks,
the old site's duplicate in-content H1s and bold-only paragraphs, which become H2 subheadings
(the page H1 is the post title).

Run: python tools/convert_blog.py
"""
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MIRROR = Path(r"E:\Wordpress Project Backup\Radiant Smiles Old Site Backup\site-mirror\blog")
OUT = ROOT / "src" / "content" / "pages" / "blog" / "posts.ts"

# Launch list (blog hub content file), with the topic each post sits under
TOPICS = {
    "best-candidate-for-dental-implants-in-yardley": "implants",
    "dental-implants-associated-costs-in-yardley": "implants",
    "natural-looking-dental-crowns-in-yardley": "implants",
    "general-dental-exam-in-yardley": "checkups",
    "general-dental-care-near-me-in-yardley": "checkups",
    "preventive-dental-treatments-near-me-in-yardley": "checkups",
    "what-to-expect-with-teeth-whitening-in-yardley": "cosmetic",
    "affordable-toothache-relief-treatment-near-me-yardley": "emergencies",
    "welcome-to-your-dentist-in-yardley": "start",
    "affordable-dentist-in-my-area-yardley": "start",
}

# Titles exactly as listed in the blog hub content file
TITLES = {
    "best-candidate-for-dental-implants-in-yardley": "Candidates for Dental Implants in Yardley",
    "dental-implants-associated-costs-in-yardley": "Dental Implant Costs in Yardley",
    "natural-looking-dental-crowns-in-yardley": "Natural Looking Dental Crowns in Yardley",
    "general-dental-exam-in-yardley": "General Dental Exam in Yardley",
    "general-dental-care-near-me-in-yardley": "General Dental Care Near Me in Yardley",
    "preventive-dental-treatments-near-me-in-yardley": "Preventive Dental Treatments Near Me in Yardley",
    "what-to-expect-with-teeth-whitening-in-yardley": "What to Expect with Teeth Whitening in Yardley",
    "affordable-toothache-relief-treatment-near-me-yardley": "Affordable Toothache Relief & Treatment Near Me, Yardley",
    "welcome-to-your-dentist-in-yardley": "Welcome to Your Dentist in Yardley",
    "affordable-dentist-in-my-area-yardley": "Affordable Dentist In My Area, Yardley",
}

# Publish dates set by the user on 21 Dec 2026 (they replace the old site's 6 Dec 2025):
# newest first, in the blog page's order
DATES = {
    "welcome-to-your-dentist-in-yardley": "2026-12-21",
    "what-to-expect-with-teeth-whitening-in-yardley": "2026-12-20",
    "affordable-dentist-in-my-area-yardley": "2026-12-18",
    "affordable-toothache-relief-treatment-near-me-yardley": "2026-12-16",
    "general-dental-care-near-me-in-yardley": "2026-12-14",
    "general-dental-exam-in-yardley": "2026-12-12",
    "preventive-dental-treatments-near-me-in-yardley": "2026-12-10",
    "natural-looking-dental-crowns-in-yardley": "2026-12-08",
    "dental-implants-associated-costs-in-yardley": "2026-12-06",
    "best-candidate-for-dental-implants-in-yardley": "2026-12-04",
}

# One new paragraph per post (user, 21 Dec 2026), placed after the block that starts with the
# first text. Facts match the service pages; no prices, so an offer change can't date a post.
ADDED = {
    "welcome-to-your-dentist-in-yardley": (
        "Our practice provides general dentistry services",
        "We’re open six days a week, including Saturdays, with same-day emergency slots every business day. New here? See [what to expect at your first visit](/patient-information/new-patients/).",
    ),
    "what-to-expect-with-teeth-whitening-in-yardley": (
        "Teeth usually don’t get discolored uniformly",
        "Our Yardley office uses custom-made trays and a gel you wear at home for about 3 to 4 hours a night, for one to two weeks. If your teeth feel sensitive, tell us.",
    ),
    "affordable-dentist-in-my-area-yardley": (
        "If you’re searching for an [affordable dentist]",
        "No dental insurance? Ask about our new patient visit and our in-office membership plan, or compare your [insurance and payment options](/patient-information/insurance-payment-options/) before you book.",
    ),
    "affordable-toothache-relief-treatment-near-me-yardley": (
        "Over-the-counter pain relief medication",
        "If your face is swollen, hold a cold compress against your cheek until you’re seen. For swelling or fever, call us and ask for a [same-day emergency appointment](/emergency-dentistry/).",
    ),
    "general-dental-care-near-me-in-yardley": (
        "Understanding the importance of these treatments",
        "Between visits, brush twice a day with a soft toothbrush and fluoride toothpaste, and floss once a day. Our [oral hygiene tips](/preventative-care/oral-hygiene/) show you how to do both properly.",
    ),
    "general-dental-exam-in-yardley": (
        "**Medical History Review:**",
        "Have you had dental X-rays in the past 12 months? Bring them along or tell us when you book, because we can use X-rays from another office if they’re recent enough.",
    ),
    "preventive-dental-treatments-near-me-in-yardley": (
        "By incorporating these treatments",
        "Some teeth need extra protection. [Dental sealants](/preventative-care/dental-sealants/) cover the grooves of the back teeth, where food gets trapped, and [fluoride treatment](/preventative-care/fluoride/) helps enamel resist decay.",
    ),
    "natural-looking-dental-crowns-in-yardley": (
        "Metal crowns are primarily used",
        "At our Yardley office, a crown usually takes two visits: one to shape the tooth and fit a temporary crown, and one to adjust and cement the finished crown.",
    ),
    "dental-implants-associated-costs-in-yardley": (
        "The position of the implant site",
        "Our current implant offer includes a free consultation and second opinion, so you can ask about the full cost before you commit. You’ll find it with our other [special offers](/special-offers/).",
    ),
    "best-candidate-for-dental-implants-in-yardley": (
        "If you’re considering getting a dental implant",
        "At your evaluation, the dentist reviews your health history and takes X-rays and, where needed, a 3D scan that shows the height and width of the bone.",
    ),
}

# Old /services/ links → the new pages (same targets as src/content/redirects.ts)
LINKS = {
    "/services/teeth-whitening/": "/cosmetic-dentistry/teeth-whitening/",
    "/services/general-dentistry/": "/family-dentistry/",
    "/services/dental-exam/": "/preventative-care/teeth-cleaning-and-check-ups/",
    "/services/dental-crowns/": "/restorative-dentistry/dental-crowns/",
    "/services/dental-implants/": "/restorative-dentistry/dental-implants/",
}


def clean_text(s: str) -> str:
    s = html.unescape(s)
    s = s.replace("\u00a0", " ")
    s = re.sub(r"\s+", " ", s)
    return s.strip()


def inline(fragment: str) -> str:
    """HTML inline content → Rich markup (**bold**, [label](href))."""
    fragment = re.sub(r"<br\s*/?>", " ", fragment)

    def link(m):
        href, label = m.group(1), re.sub(r"<[^>]+>", "", m.group(2))
        href = re.sub(r"^https?://www\.radiant-smiles\.com", "", href)
        href = re.sub(r"^\.\./\.\./", "/", href)
        href = re.sub(r"index\.html$", "", href)
        if "tel:" in href:
            href = "tel:+12158604600"
        for old, new in LINKS.items():
            if href.rstrip("/").endswith(old.rstrip("/")):
                href = new
        return f"[{clean_text(label)}]({href})"

    fragment = re.sub(r'<a[^>]*href="([^"]+)"[^>]*>(.*?)</a\s*>', link, fragment, flags=re.S)

    def bold(m):
        inner = clean_text(re.sub(r"<[^>]+>", "", m.group(1)))
        return f"**{inner}**" if inner else " "

    fragment = re.sub(r"<strong[^>]*>(.*?)</strong\s*>", bold, fragment, flags=re.S)
    fragment = re.sub(r"<[^>]+>", "", fragment)
    text = clean_text(fragment)
    # A bold run that holds a link reads better as the link alone
    text = re.sub(r"\*\*(\[[^\]]+\]\([^)]+\))\*\*", r"\1", text)
    text = text.replace("** **", " ").replace("****", "")
    return re.sub(r"\s+([.,;:])", r"\1", text).strip()


# Obvious slips in the published posts, fixed in place (listed for the content team)
FIXES = [
    ("personalized care and -of-the-art treatments", "personalized care and state-of-the-art treatments"),
    ("**Increased Self-esteem: F**eeling", "**Increased Self-esteem:** Feeling"),
    ("The location of the dental practise", "The location of the dental practice"),
    ('/preventative-care/teeth-cleaning-and-check-ups/)of the mouth', '/preventative-care/teeth-cleaning-and-check-ups/) of the mouth'),
    # Proofreading, 20 Nov 2026
    ('living tooth.Once', 'living tooth. Once'),
    ('staining is known', 'staining are known'),
    ('dead tooth that has root canal', 'dead tooth that has had a root canal'),
    ('**Check-ups and Exams** Regular', '**Check-ups and Exams:** Regular'),
    ('somewhere in-between', 'somewhere in between'),
    ('an injured pulp or infection,', 'an injured pulp or infection'),
    ('extraction of infected tooth', 'extraction of an infected tooth'),
    ('Dental implants refer to a biocompatible fixture', 'A dental implant refers to a biocompatible fixture'),
    ('up to date with latest', 'up to date with the latest'),
    ('Dental implants surgical placement', 'Dental implant surgical placement'),
    ('recommend Zirconium', 'recommend zirconium'),
    ('about [Dental Crowns in Yardley](/restorative-dentistry/dental-crowns/) please contact', 'about [dental crowns in Yardley](/restorative-dentistry/dental-crowns/), please contact'),
]


def blocks_from(content: str):
    content = re.sub(r"<style>.*?</style>", "", content, flags=re.S)
    content = re.sub(r"<p>\s*<img[^>]*>\s*</p>", "", content)
    content = re.sub(r"<div[^>]*>\s*<img[^>]*>.*?</div>", "", content, count=1, flags=re.S)
    out = []
    for m in re.finditer(r"<(h1|h2|h3|p|ul)[^>]*>(.*?)</\1\s*>", content, flags=re.S):
        tag, body = m.group(1), m.group(2)
        if tag in ("h1", "h2", "h3"):
            t = clean_text(re.sub(r"<[^>]+>", " ", body))
            if t:
                out.append({"h2": t})
        elif tag == "ul":
            items = [inline(li) for li in re.findall(r"<li[^>]*>(.*?)</li\s*>", body, flags=re.S)]
            for old, new in FIXES:
                items = [i.replace(old, new) for i in items]
            items = [i for i in items if i]
            if items:
                out.append({"ul": items})
        else:
            if "<img" in body:
                continue
            t = inline(body)
            for old, new in FIXES:
                t = t.replace(old, new)
            if not t:
                continue
            # A paragraph that is only bold text is a subheading on the old site
            bold_only = re.fullmatch(r"\*\*([^*]+)\*\*", t)
            if bold_only:
                out.append({"h2": bold_only.group(1).strip()})
            else:
                out.append({"p": t})
    return out


def add_paragraph(slug: str, blocks):
    after, text = ADDED[slug]
    starts = [i for i, b in enumerate(blocks) if (b.get("p") or b.get("h2") or b["ul"][0]).startswith(after)]
    assert len(starts) == 1, (slug, after, starts)
    blocks.insert(starts[0] + 1, {"p": text})


def article(slug: str) -> str:
    s = (MIRROR / slug / "index.html").read_text(encoding="utf-8")
    m = re.search(r'<div id="content" class="clearfix">(.*?)<div class="metadata">', s, flags=re.S)
    return m.group(1)


def first_sentence_excerpt(blocks, limit=150):
    for b in blocks:
        if "p" in b:
            text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", b["p"]).replace("**", "")
            sentence = re.split(r"(?<=[.!?])\s", text)[0]
            if len(sentence) <= limit:
                return sentence
            cut = sentence[:limit].rsplit(" ", 1)[0].rstrip(",;:")
            return cut + "…"
    return ""


def meta_description(blocks, limit=155):
    text = ""
    for b in blocks:
        if "p" in b:
            text += " " + re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", b["p"]).replace("**", "")
        if len(text) > limit:
            break
    text = text.strip()
    if len(text) <= limit:
        return text
    sentences = re.split(r"(?<=[.!?])\s", text)
    out = ""
    for sentence in sentences:
        if len(out) + len(sentence) + 1 > limit:
            break
        out = (out + " " + sentence).strip()
    return out or text[:limit].rsplit(" ", 1)[0] + "…"


def main():
    posts = []
    for slug in TOPICS:
        blocks = blocks_from(article(slug))
        add_paragraph(slug, blocks)
        posts.append(
            {
                "slug": slug,
                "title": TITLES[slug],
                "topic": TOPICS[slug],
                "date": f"{DATES[slug]}T00:00:00",
                "excerpt": first_sentence_excerpt(blocks),
                "description": meta_description(blocks),
                "blocks": blocks,
            }
        )
    posts.sort(key=lambda p: p["date"], reverse=True)
    body = json.dumps(posts, ensure_ascii=False, indent=2)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(
        '/* Generated by tools/convert_blog.py from the old site mirror (copy of the live site, 2026-10-06). Do not edit by hand. */\n'
        'import type { BlogPost } from "./types";\n\n'
        f"export const posts: BlogPost[] = {body};\n",
        encoding="utf-8",
    )
    for p in posts:
        print(p["date"], p["slug"], len(p["blocks"]), "blocks |", p["excerpt"][:70], "| meta", len(p["description"]))


if __name__ == "__main__":
    main()
