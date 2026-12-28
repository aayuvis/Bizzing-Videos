# The Instagram helper

Instagram's API has no way to set a future date. So the Studio page schedules each video on **YouTube and Facebook**, and this helper copies it to **Instagram** once Facebook has published it. It runs every hour at 23 minutes past, on GitHub, for free.

It copies a video only if all of these are true: it went public on the Page in the last 26 hours, it's upright, it's 3 seconds to 15 minutes long, and Instagram doesn't have a post with the same first line. It copies at most two an hour.

## Switch it on (once)

1. **Make a key.** In [Meta business settings, System users](https://business.facebook.com/settings/system-users), add a system user. Give it the Bizzing Hive Page, the Instagram account and the Bizzing Hive Studio app, all with full control. Press **Generate token**, choose the app, choose **Never** expires, and tick `instagram_basic`, `instagram_content_publish`, `pages_show_list` and `pages_read_engagement`.
2. **Give it to GitHub.** Add it as a [repository secret](https://github.com/aayuvis/Bizzing-Videos/settings/secrets/actions/new) called `META_TOKEN`. Never paste it in a chat, a file or the Studio page.
3. **Try it.** Open [Actions, Instagram helper](https://github.com/aayuvis/Bizzing-Videos/actions/workflows/instagram.yml) and press **Run workflow**.

## Good to know

- GitHub runs timed jobs only from the repository's **default branch**, so this file has to be merged there first.
- GitHub pauses timed jobs in a public repository after 60 days with no commits. It emails you; one press switches them back on.
- The logs are public, so the helper prints no titles, account names or keys.
- Instagram captions can't hold a tappable link, so also put bizzinghive.com in your Instagram bio.
- The helper turns on Instagram's own AI label, because Meta requires it on a Reel with a realistic AI voice.
- Test it without an account: `node --test hub/instagram/mirror.test.mjs`
