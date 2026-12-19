# centralctjunkremoval.com

Static site for Central CT Junk Removal (Middletown, CT). Built by Bright Climb.

- `index.html`: homepage. Quote form posts to FormSubmit, which emails info@centralctjunkremoval.com (first submission sends a one-time activation email to that inbox).
- `thank-you.html`: where the form lands after sending.
- Before/after slider: add pairs to the `JOBS` array in `index.html` (images in `assets/jobs/`).

Build: `python3 build.py OUT [--preview] [--staging HOST]`, then copy `assets/` into OUT.

Not live yet: the domain still points to the old Hostinger site. Client preview runs at https://ccjr.brightclimb.com (built with `--staging ccjr.brightclimb.com`: noindex on every page, CNAME = preview host).

Go-live: rebuild with `python3 build.py .` (no `--staging`, so noindex goes and CNAME becomes centralctjunkremoval.com), point the client's DNS at GitHub Pages, then delete the `ccjr` CNAME record in brightclimb.com DNS at Hostinger.
