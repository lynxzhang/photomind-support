# PhotoMind · 拾光相册

[PhotoMind](https://lynxzhang.github.io/photomind-support/) is an iPhone, iPad and Mac app by Xiang Zhang. You can search your library by describing a scene, compare similar pictures and review duplicates before deleting them. This public repository contains support materials for [PhotoMind on the App Store](https://apps.apple.com/us/app/photomind-photo-cleaner/id6813139494). It does not contain the app’s source code.

## Try it without personal photos

Use the [review kit](https://lynxzhang.github.io/photomind-support/press/) to test PhotoMind or another app. Five synthetic photos, a byte-for-byte copy and a silent video let you check three different questions. Record your own results before opening the developer’s examples.

| Question | Try it | Check the example |
| --- | --- | --- |
| Does search work without a network connection? | Let the app finish setup with local originals, go offline and try a new description. | [Offline setup and iCloud limits](https://lynxzhang.github.io/photomind-support/guides/find-photos-by-description/#airplane-mode) |
| Does search jump to the right point in a video? | Search for PARKING in the silent clip. Record whether you get a clip, a time or no match. | [Play the clip one second at a time](https://lynxzhang.github.io/photomind-support/guides/search-inside-iphone-videos/#test) |
| Can I tell copies from different expressions? | Compare the two dog files with the two portraits. Check which images would be removed, then leave without deleting. | [Review duplicates and similar shots](https://lynxzhang.github.io/photomind-support/guides/delete-duplicate-photos-iphone/#review) |

The [nine recorded searches](https://lynxzhang.github.io/photomind-support/guides/iphone-photo-search-test/#results) include examples where the scene was absent. These are developer tests on a small sample. Results can vary with the app version, library and device.

## Product help

- [Search photos and videos by scene](https://lynxzhang.github.io/photomind-support/ai-photo-search/) and [choose a photo to keep](https://lynxzhang.github.io/photomind-support/guides/find-family-photos-and-videos-on-iphone/)
- [Clean up an iPhone library](https://lynxzhang.github.io/photomind-support/photo-cleaner/) and [check free limits by version](https://lynxzhang.github.io/photomind-support/guides/iphone-photo-cleaner-without-subscription/#daily-limit)
- [Check files on an external Mac drive](https://lynxzhang.github.io/photomind-support/guides/find-duplicate-photos-external-drive-mac/) and [check Mac version differences](https://lynxzhang.github.io/photomind-support/support-mac.html#pro-en)
- [iPhone and iPad support](https://lynxzhang.github.io/photomind-support/en.html) · [中文帮助](https://lynxzhang.github.io/photomind-support/zh-Hans.html) · [Other languages](https://lynxzhang.github.io/photomind-support/languages/)

The website does not accept photo uploads. Selected English pages count views and App Store link clicks using self-hosted analytics. See the [website and iOS privacy notice](https://lynxzhang.github.io/photomind-support/privacy.html) and [Mac privacy notice](https://lynxzhang.github.io/photomind-support/privacy-mac.html).

## Website maintenance

The live GitHub Pages site is published from the [gh-pages branch](https://github.com/lynxzhang/photomind-support/tree/gh-pages). Use that branch to check the published pages. Run `python3 .github/check_site.py` from its root before publishing changes.
