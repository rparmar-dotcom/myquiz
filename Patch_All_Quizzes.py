import os

HOOK_CODE = """<script>
(function() {
  const BANK_KEY = "wrong_questions_bank_v1";
  const origSelect = window.selectOption;
  if (typeof origSelect === "function") {
    window.selectOption = function(qIdx, optIdx) {
      const already = (typeof userAnswers !== "undefined" && userAnswers[qIdx] !== undefined);
      origSelect(qIdx, optIdx);
      if (!already && typeof QUIZ_DATA !== "undefined" && QUIZ_DATA[qIdx]) {
        const item = QUIZ_DATA[qIdx];
        if (optIdx !== item.ans) {
          try {
            const bank = JSON.parse(localStorage.getItem(BANK_KEY) || "[]");
            const sKey = (typeof STORAGE_KEY !== "undefined") ? STORAGE_KEY : document.title;
            const entryId = sKey + "_q_" + qIdx;
            const entry = {
              id: entryId,
              setKey: sKey,
              setTitle: document.title,
              qNumber: qIdx + 1,
              q: item.q,
              options: item.options,
              ans: item.ans,
              exp: item.exp || "",
              wrongChosen: optIdx,
              retryChosen: undefined,
              resolved: false
            };
            const existing = bank.findIndex(x => x.id === entryId);
            if (existing >= 0) bank[existing] = entry;
            else bank.push(entry);
            localStorage.setItem(BANK_KEY, JSON.stringify(bank));
          } catch (err) {
            console.error("Wrong bank save error:", err);
          }
        }
      }
    };
  }
})();
</script>
</body>"""

def read_any_text(path):
    with open(path, "rb") as f:
        raw = f.read()
    for enc in ("utf-8", "utf-8-sig", "cp1252", "latin1"):
        try:
            return raw.decode(enc), enc
        except UnicodeDecodeError:
            continue
    return raw.decode("utf-8", errors="replace"), "utf-8-replace"

def patch_folder(folder="."):
    updated = 0
    for root, _, files in os.walk(folder):
        for fname in files:
            if not fname.lower().endswith(".html"):
                continue
            if fname in ("index.html", "Wrong_Questions_Practice.html", "wrong_tracker_hook.html"):
                continue
            fpath = os.path.join(root, fname)
            text, _ = read_any_text(fpath)
            if "wrong_questions_bank_v1" not in text and "</body>" in text:
                new_text = text.replace("</body>", HOOK_CODE, 1)
                with open(fpath, "w", encoding="utf-8") as f:
                    f.write(new_text)
                updated += 1
    print(f"Total quiz HTML files patched: {updated}")

if __name__ == "__main__":
    patch_folder(".")
