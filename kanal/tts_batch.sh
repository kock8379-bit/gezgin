#!/bin/bash
# Kullanım: tts_batch.sh <ad> <satir_dosyasi.txt> [stil]
# <ad> "-en" ile bitiyorsa İngilizce okunur. Satır dosyası: her sahne bir satır (isteğe bağlı "<short pause>" ile).
# TEK Gemini isteği harcar (ücretsiz kota ~10/gün, 11:00 TR'de sıfırlanır). Çıktı: /home/claude/shorts/vo_bodi/<ad>.wav
set -e
AD="$1"; SRC="$2"; STIL="${3:-}"
cd /home/claude/gezgin
git checkout -q seslendirme && git -c push.negotiate=true pull -q --rebase origin seslendirme || true
mkdir -p tools/ses
{ echo "# $AD"; sed 's/<short pause>//g' "$SRC" | sed '/^\s*$/d' | awk 'BEGIN{ORS=""} {if(NR>1) print " <short pause> "; print}'; echo; } > "tools/ses/$AD.txt"
git add "tools/ses/$AD.txt"
git -c user.name="Claude" -c user.email="noreply@anthropic.com" commit -q -m "Seslendirme metni: $AD" -m "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" || true
git -c push.negotiate=true push -q origin seslendirme 2>&1 | grep -v negotiat || true
BEFORE=$(gh run list -R kock8379-bit/gezgin -w ses.yml -L 1 --json databaseId -q '.[0].databaseId' 2>/dev/null || echo 0)
gh workflow run ses.yml -R kock8379-bit/gezgin --ref seslendirme -f metin="$AD.txt" -f ses=Bodi -f stil="$STIL"
for i in $(seq 30); do sleep 6; RID=$(gh run list -R kock8379-bit/gezgin -w ses.yml -L 1 --json databaseId -q '.[0].databaseId'); [ "$RID" != "$BEFORE" ] && break; done
for i in $(seq 120); do S=$(gh run view $RID -R kock8379-bit/gezgin --json status,conclusion -q '.status+" "+.conclusion'); echo "$S" | grep -q completed && break; sleep 10; done
echo "run $RID: $S"
gh run view $RID -R kock8379-bit/gezgin --log 2>/dev/null | grep -E "✓|Bitti|429|reddedildi|üretilemeyen" | cut -c1-200 | sed -E 's/AIza[0-9A-Za-z_-]+/***/g'
D=/tmp/tts_$RID; mkdir -p $D; gh run download $RID -R kock8379-bit/gezgin -D $D
mkdir -p /home/claude/shorts/vo_bodi; cp "$(find "$D" -name "$AD.wav" | head -1)" "/home/claude/shorts/vo_bodi/$AD.wav" && echo "OK /home/claude/shorts/vo_bodi/$AD.wav"
