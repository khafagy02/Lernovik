# Lernovik 2.0 | ليرنوفيك

Vocabulary-only Netzwerk learning app. Arabic RTL default, English/German language switching, light/dark modes and responsive learning sessions.

## Get the full source

Download `Lernovik-public-source.zip` and extract it into a folder before using the commands below. The archive contains the complete source tree (including web, worker, content, and scripts), not just the root files shown here.

## Run and validate

- `npm run build` builds the Worker with embedded web assets and hosting metadata.
- `npm test` runs client/data regression tests, Worker APIs and learning-state migration.
- `python scripts/audit-vocabulary.py` repeats the targeted vocabulary cleanup and validates every record (stable IDs, complete bilingual example, source reference, chapter, image index, uniqueness). This is a structural check, not a certification of every OCR word against the original PDF.
- `content/b1` holds extraction rows and manually authored bilingual vocabulary examples. Source PDFs are not included.

## Data & privacy

The application contains 5,467 vocabulary entries from the supplied A1, A2 and B1 glossaries, including 2,007 B1 entries; B2 requires its glossary. Arabic meanings for B1 are translated from the English source. Learner-created examples are distinguished from source extracts. Entries whose source still needs a visual check remain flagged. Every A1 (1,974), A2 (1,486), and B1 (2,007) entry has a non-photographic cartoon illustration, across all 36 chapters. Generated featured atlases and curated composite cartoon pictograms use local, compact WebP assets. Noto Emoji artwork is credited in content/a1-art/NOTICE.txt. Contextual or ambiguous images are excluded from standalone picture-quiz prompts. The illustration associations are stored by vocabulary ID in content/a1-art, content/a2-art, content/a2-rest-art and content/b1-art.

Progress, favorites, notebooks and study goals are stored locally (LocalStorage and IndexedDB) in account-specific namespaces. Legacy device progress migrates to the first verified account on this previously owner-private Site; the original snapshot remains as a backup. Cloud sync is optional, authenticated and revision guarded via the existing Worker. Locally recorded audio is temporary and not uploaded. Pronunciation uses installed German system/browser voice or an authorized imported audio URL; no speech-assessment scoring is claimed. Export a backup before moving to another device or reinstalling.

## Android/PWA readiness

The manifest includes app name, language, icon sizes, scope, standalone display and daily-word shortcut. The service worker caches core vocabulary and app assets with an atomic core installation and keeps API responses out of its cache. Offline availability depends on successful caching and device storage; system speech may require a downloaded language pack.

The hosted Site remains private to the owner. A genuine APK requires a separate Android packaging and device test step. A URL-only WebView wrapper may require sign-in; browser session cookies are not guaranteed to transfer. A bundled APK must use packaged local assets, a supported WebView origin, local storage, microphone and TTS bridges if necessary, and an appropriate authentication flow for cloud features. Do not embed private access credentials. No APK has been built by this revision.


## Sign in and deployment

The hosted site uses Sites-managed ChatGPT authentication, not an embedded password form or a fabricated OAuth provider. Open **My profile / حسابي** for the actual account status, sign-in, sign-out and sync controls. The site's owner-only audience is preserved. `GET /api/account` reports the verified identity from the hosting platform. Account-bound write requests reject mismatched identity. No passwords, OAuth client secrets or access tokens are stored in the project or browser local storage. Offline access uses the last verified account's local data, not an active authenticated cloud session; sign-out removes the active account marker.

Google sign-in can be selected from the platform sign-in screen if it is offered for the user's ChatGPT account. An independent Google OAuth login is **not configured or supported by the current Sites integration**. For a separately hosted app, configure a supported authentication provider (for example, Supabase Auth with Google OAuth) and verify its tokens server-side before granting access to learner records. Do not expose the existing Worker behind an untrusted public endpoint that permits arbitrary clients to supply the Sites identity headers.

The repository contains the application source, illustrations, vocabulary, and D1 schema, but not user progress, auth credentials or the original source PDFs. This repository is public at the owner's request. The vocabulary references source glossaries; confirm any applicable redistribution rights before republishing the learning data. GitHub repository upload alone does not deploy the Worker, configure authentication, or produce an APK. `.openai/hosting.json` is the existing Sites deployment configuration, not a standalone hosting configuration.

## Public source snapshot

This snapshot includes the current complete A1/A2/B1 cartoon artwork, vocabulary database, editing scripts, tests and initial D1 schema. Superseded, unreferenced photographic atlases are retained only in the owner's full backup, not the public mirror. The original hosting project identifier was replaced with `YOUR_SITES_PROJECT_ID`. Use your own supported hosting/auth setup; the repository does not include credentials, original PDF files, user-generated progress, or a live Google OAuth configuration. Install Node.js 22+ and ImageMagick for the production build, then run `npm run build` and `npm test` (plus `node scripts/test-sw.mjs`). The `npm run dev` command starts the local guest-mode preview.

## Lernovik 2.0 learning update

- Smart session queue weights due dates, unresolved mistakes, repeated performance and review intervals; fills missing review/new quotas from available selected vocabulary.
- Guided four-stage chapter journey uses the existing chapter-scoped quiz engine and stores actual completed-stage results locally. Passing the final check requires at least 80% on the answered full session; journey completion does not certify chapter mastery.
- 36 original bilingual mini-stories (one for every A1/A2/B1 chapter) reference only existing target entries in their own chapter; word links, optional Arabic translation, playback and story quiz.
- Speaking challenge compares German speech-recognition transcripts with accepted headword variants. Requires browser support, explicit consent, permission and connectivity; browser/provider may process the audio. No recording or transcript is saved by Lernovik, no phonetic score is claimed. Manual recording/playback remains available.
- Audio study optionally plays German words, meanings, example sentences, and Arabic translations, with repetitions, rate, pauses and local-voice selection. Screen-lock/background playback depends on platform.
- Curated lexical relation lists, illustrated print/PDF via browser print dialog, correction notes and searchable quality flags. 13 clearly identified A1 OCR/meaning fixes preserve original source text, IDs, art paths and verification flags. All 5,467 records remain; 4,749 still carry source-verification flags. Structural coverage is not a word-by-word human accuracy certification.
- Offline v20 caches core first, migrates cached atlas images from older versions, downloads selected picture packs on demand, and verifies actual cache presence before reporting readiness. Shared atlas files are reused; removing a chapter from the list does not delete shared cache. Offline speech requires installed voices.
- Optional local timed reminders work while the app is open and on reopening after the chosen time. Closed-app push is not implemented. Browser notification permission is opt-in.
- Existing account authentication, cloud sync contract, database schema and hosting audience are unchanged; new journey/reminder/correction preferences are device-local. B2 is not added.
- QA: `npm run build && npm test && node scripts/test-v2.mjs && node scripts/test-sw.mjs && node scripts/validate-artifact.mjs`. Android-specific checks still require a physical device/emulator (installation, offline cold start, microphone/TTS, PDF save, notification permission, resume and WebView login). No APK is built here.
