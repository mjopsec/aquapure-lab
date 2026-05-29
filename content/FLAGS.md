# Operation ClearWater — Flag Registry (INSTRUCTOR ONLY)

| # | Task                  | Flag                                          | Location / mechanic                                            |
|---|-----------------------|-----------------------------------------------|----------------------------------------------------------------|
| 1 | Recon                 | `ICSSI{r3c0n_4qu4pur3_3mpl0y33_h4rv3st}`      | www: HTML comment in index.html + `/.well-known/security.txt`  |
| 2 | Initial Access        | `ICSSI{spr4y3d_4nd_pr4y3d_v4l1d_4cc0unts}`    | portal dashboard after `john.smith:Summer2025!`                |
| 3 | Foothold              | `ICSSI{f00th0ld_0n_th3_1t_w0rkst4t10n}`       | HR-WS01 `~/Desktop/user_flag.txt`                              |
| 4 | Lateral Movement      | `ICSSI{cr3d_r3us3_g0t_m3_t0_3ng_ws}`          | FILE-SRV `IT-Vault.kdbx` (master `aquapure`) entry notes       |
| 5 | OT Discovery          | `ICSSI{w3lc0m3_t0_th3_0t_n3tw0rk}`            | ENG-WS01 `~/Desktop/eng_flag.txt`                              |
| 6 | Process Understanding | (answer) `NAOH_DOSING_SP @ 40001` / 111 ppm   | P&ID + tag_database.csv (no token; platform Q&A)               |
| 7 | Impact (DYNAMIC)      | `ICSSI{0ldsm4r_r3pl4y_n40h_x100_ph_4l4rm}`    | PLC-01 IR 50+ (ASCII) — only while pH-HIGH alarm active        |

## Credentials
- Portal / HR-WS01 SSH: `john.smith : Summer2025!`
- ENG-WS01 SSH/VNC: `david.wilson : Wils0n.Eng!2024`
- KeePass master: `aquapure`
- SMB share `\\FILE-SRV\IT`: `john.smith : Summer2025!`

## Re-keying
Change the impact flag in `.env` (`IMPACT_FLAG=`). Change the static flags via
build args in each service Dockerfile (FOOTHOLD_FLAG, LATERAL_FLAG, ENG_FLAG) and
in www/portal sources, then `docker compose build`. Keep `content/CANON.md` in sync.
