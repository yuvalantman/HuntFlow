# Third-party components

Policy: `.kiro/steering/tech.md` (dependencies and licences). Versions are pinned in `uv.lock`.

| Component | Version | Licence | Used for | Added |
| --- | --- | --- | --- | --- |
| email-validator | 2.4.0 | Unlicense (public domain) | Email syntax check without DNS lookups (DEC-01, ACC-01.2) | T-04 |
| dnspython (dependency of email-validator) | 2.9.2 | ISC | Not called: deliverability checks are off | T-04 |
| idna (dependency of email-validator) | 3.22 | BSD-3-Clause | Internationalised domain name handling | T-04 |
| sqlalchemy | 2.1.10 | MIT | ORM, engine and database base (`app/db.py`) | T-03 |
| alembic | 1.20.1 | MIT | Schema migrations, run at startup | T-03 |
| fastapi | 0.170.9 | MIT | Web framework and app lifespan | T-03 |
| uvicorn | 0.58.0 | BSD-3-Clause | ASGI server that runs the app | T-03 |

Note: the Unlicense is not on the `tech.md` permissive list (MIT, BSD, Apache-2.0, ISC, 0BSD). It places the code in the public domain with no copyleft or attribution duty. The team should confirm it is acceptable.
