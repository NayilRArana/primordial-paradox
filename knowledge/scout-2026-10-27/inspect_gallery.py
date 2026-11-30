"""Inspect the saved Cerebral Valley gallery page for project records."""
import json
import re
import os

OUT = os.path.dirname(os.path.abspath(__file__))
raw = open(os.path.join(OUT, "cv_gallery_html.bin"), "rb").read().decode("utf-8", "replace")
print("chars", len(raw))

# The page is a Next.js app: text lives in self.__next_f.push strings
pushes = re.findall(r'self\.__next_f\.push\(\[1,"(.*?)"\]\)', raw, re.S)
print("push chunks:", len(pushes))
blob = "".join(pushes)
blob = blob.encode().decode("unicode_escape", "replace")
print("blob chars", len(blob))
open(os.path.join(OUT, "cv_gallery_payload.txt"), "w", encoding="utf-8").write(blob)

for key in ["hackathonPublicVotingEnabled", "showHackathonGallery", "hackathonJudgingOpen",
            "hackathonGalleryWhitelistedSubmissionIds", "projectCount", "submissions",
            "projectName", "hackathonSubmission"]:
    hits = [m.start() for m in re.finditer(re.escape(key), blob)]
    print("%-42s %d" % (key, len(hits)))
    for h in hits[:3]:
        print("     ...", blob[max(0, h - 120):h + 200].replace("\n", " "))

# plain text of the page for prose reading
text = re.sub(r"<script.*?</script>", " ", raw, flags=re.S)
text = re.sub(r"<style.*?</style>", " ", text, flags=re.S)
text = re.sub(r"<[^>]+>", " ", text)
text = re.sub(r"\s+", " ", text)
open(os.path.join(OUT, "cv_gallery_text.txt"), "w", encoding="utf-8").write(text)
print("\nTEXT head:\n", text[:1500])
