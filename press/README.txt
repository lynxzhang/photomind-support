PhotoMind review kit | December 31, 2026
Prepared by Xiang Zhang, the developer of PhotoMind. For independent testing.
App Store ID 6813139494
https://apps.apple.com/us/app/photomind-photo-cleaner/id6813139494
https://lynxzhang.github.io/photomind-support/press/

Start with your own observations
-------------------------------
For a short test, open field-notes.html in a desktop browser. It works
offline. Expand the form to record three searches. Save your observations
as a CSV for each app before closing or reloading the page. No real photos,
uploads or account are required for this worksheet.

Short test in field-notes.html
1. blue boat on the sand
2. a boat by the water (after going offline)
3. snowy mountains (then restore your previous network settings)

Full test, including nine English searches
-----------------------------------------
Open comparison.csv and work on a copy. Use one copy per
app and device. Record app version, OS, access and whether originals are
local. Mark unsupported or unavailable tasks separately from failed tests.
Choose your favorite of the two sandcastle pictures before asking any app.
No deletion is needed. Do not use personal media for these checks.

1. On iPhone, save the five distinct JPEGs from samples/ to Photos. Leave
   pm-dog-copy.jpg and the movie out for now. Give each app access to the
   same items. Let any downloads and analysis finish. Try the nine English
   phrases, recording the first result and any uncertainty label.
2. For an offline check, keep the originals locally. Disable Wi-Fi and
   cellular data, reopen the app and try a fresh description. Check whether
   a result opens at full size. Restore your previous network settings.
   This tests availability offline. It cannot prove what happens online.
3. Add pm-sign.mov separately. Search visible text for PARKING. Compare
   the suggested time with the frame you see. Try describing the scene
   separately. This clip is silent.
4. Try the dog copy last. Photos can skip an import. Verify there are two
   files before scoring duplicate detection. For a reliable file-level
   check on Mac, use the extracted samples/ folder directly. Check the
   file paths, the selected copy and the selection after changing it.
5. Optionally use a separate test Photos library on Mac containing only
   pm-sunset.jpg. Confirm the app has access to the intended library. Check
   which files it thinks are already in Photos. Skip this test if it would
   require changing your primary library or iCloud settings.
6. Keep your own results before opening developer-data/. Report misses as
   well as hits. The last two worksheet rows are optional workflow tests.

Optional language check
-----------------------
For each language, replace the first three inputs on a new copy of
comparison.csv. Record the interface language and exact words in your notes.
Deutsch: ein blaues Boot im Sand / ein Boot am Wasser / schneebedeckte Berge
Français: un bateau bleu sur le sable / un bateau au bord de l’eau /
des montagnes enneigées
These prompts have no developer scores.

What is included
----------------
samples/ contains five distinct synthetic demo photos, one unchanged copy
and one four-second silent movie. sha256.txt lists their hashes. On a Mac,
open Terminal in the extracted kit folder and run
  (cd samples && shasum -a 256 -c ../sha256.txt)

developer-data/search-results.csv contains the first results for five
distinct photos in an iPhone 16 Pro simulator, iOS 26.5, development build
1.4.5 (111). These component checks do not measure real-device performance.
Method and limits
https://lynxzhang.github.io/photomind-support/guides/iphone-photo-search-test/#method

developer-data/bike-1440p-results.csv measures compression of a different
13.96-second bike clip. The bike clip is not included. Do not compare
those byte counts with the four-second sign movie.
Source, settings and limits
https://lynxzhang.github.io/photomind-support/guides/compress-video-iphone/#quality-levels

App screenshots with version notes
https://lynxzhang.github.io/photomind-support/press/#screenshots
Mac folder test
https://lynxzhang.github.io/photomind-support/guides/find-duplicate-photos-external-drive-mac/#folder-test

Record your platform and version
Mac 1.4.6 includes free search and 2 GB of cleanup in total.
Mac version differences
https://lynxzhang.github.io/photomind-support/support-mac.html#pro-en

iPhone and iPad 2.1
Search and browsing are free. Each device allows up to 20 deletions a day
for free, including up to 2 videos. Only completed deletions count.
Try Shuffle & Sort and undo a choice before review. Compare up to five
seconds of video for free. Full compression, unlimited cleanup, ID photos,
privacy masks, searchable PDFs and custom exports require Pro.
Weekly Pro renews automatically until canceled. Eligible new subscribers
can try it free for 3 days. Lifetime Pro is a one-time purchase. Both
support Family Sharing on iPhone, iPad and Mac. Existing monthly and
yearly subscriptions retain access while active. Check the purchase
screen in the tested version for availability, trial terms and pricing.
https://lynxzhang.github.io/photomind-support/en.html#pro
Developer contact
zhangxiang_0318@126.com
