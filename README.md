# Niche Finder Agent

Roz naye, chhote, faceless English channels dhoondta hai jo lambi videos se zyada views le rahe hain,
un ki viral videos nikalta hai aur Roman Urdu mein batata hai ke woh kyun chalin.

## Shartein (`config.json` mein badal sakte hain)
| Shart | Value |
|---|---|
| Channel ki umar | 30 se 153 din |
| Subscribers | 1,000 se 5,000 |
| Views | rozana 5,000 ya zyada, sirf lambi videos se |
| Kam az kam chali hui videos | 3 (har aik par 5,000+ views) |
| Viral | channel ke aam views se 3 guna |
| Lambi video | 3 minute se zyada (Shorts shamil nahi) |
| Channels chahiye | 15 |

Bachon ke channels, copy content, bare slideshow aur purane channels jin ka naam badla gaya ho, nikal diye jate hain.

## Step 1: GitHub
1. Nayi **Public** repo banayein, naam `niche-finder`. (Report sab ko nazar aayegi, keys nahi. Chhupani ho to
   **Private** rakhein; roz ka aik chhota run free minutes mein aa jana chahiye.)
2. Zip extract karein. Repo mein **uploading an existing file** par click karke folder ke **andar ki** sab cheezein
   drag karein, `.github` samait, phir **Commit changes**.
3. Dekhein ke `.github/workflows/find.yml` repo mein maujood hai. Agar nahi: **Add file > Create new file**,
   naam mein `.github/workflows/find.yml` likh kar us file ka text paste karein.

## Step 2: Gemini key
https://aistudio.google.com > **Get API key**. Us project par billing on na karein.

## Step 3: YouTube key
1. https://console.cloud.google.com par project banayein.
2. **APIs & Services > Library > YouTube Data API v3 > Enable**
3. **Credentials > Create credentials > API key**. Key ko sirf **YouTube Data API v3** tak restrict kar dein.
Is agent ko aap ke YouTube account ki ijazat nahi chahiye.

## Step 4: Keys GitHub mein dalein
**Settings > Secrets and variables > Actions > New repository secret**
- `GEMINI_API_KEY`
- `YT_API_KEY`

Keys kisi ko na bhejein aur kisi file mein na likhein.

## Step 5: Chalayein
**Actions > Find niches > Run workflow**. Phir repo mein **REPORT.md** kholein. `channels.csv` Excel mein khulti hai.

Agent roz 13:37 (Pakistan) khud chalta hai jab tak 15 channels na mil jayein, phir ruk jata hai.
Nayi talash ke liye Run workflow mein **reset** chunein.

## Masla aaye to
- **Channels kam mil rahe hain:** yeh shartein sakht hain. 4 ya 5 din baad `config.json` mein
  `daily_views_min` 3000 ya `subscribers_max` 10000 karein.
- **Gemini HTTP 429:** free limit khatam. Agent kal wahin se jari rakhega.
- **Gemini HTTP 404:** Settings > Secrets and variables > Actions > **Variables** mein `GEMINI_MODELS` bana kar
  AI Studio wale maujooda Flash model ka naam likhein.
- **Report save nahi hui (403):** Settings > Actions > General > Workflow permissions > **Read and write**.
