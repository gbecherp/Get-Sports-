import argparse
import os
from urllib.parse import urljoin

import yaml
from bs4 import BeautifulSoup

from getsports.core.http import fetch_html


def load_sites_config():
    root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
    cfg_path = os.path.join(root, "config", "sites.yaml")

    if not os.path.exists(cfg_path):
        raise FileNotFoundError(f"Config não encontrada: {cfg_path}")

    with open(cfg_path, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f) or {}

    if "sites" in data and isinstance(data["sites"], dict):
        return data["sites"]

    return data


def pick(site_cfg: dict, *keys: str, default=None):
    for k in keys:
        if k in site_cfg and site_cfg[k]:
            return site_cfg[k]
    return default


def extract_list_links(html: str, base_url: str, selector: str):
    soup = BeautifulSoup(html, "html.parser")
    els = soup.select(selector)

    links = []
    for el in els:
        href = el.get("href")
        if not href:
            continue
        links.append(urljoin(base_url, href))

    # remove duplicados mantendo ordem
    seen = set()
    out = []
    for u in links:
        if u not in seen:
            seen.add(u)
            out.append(u)

    return out


def extract_text(html: str, selector: str):
    if not selector:
        return ""

    soup = BeautifulSoup(html, "html.parser")
    el = soup.select_one(selector)

    if not el:
        return ""

    return " ".join(el.get_text(" ", strip=True).split())


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--site", help="id do site no sites.yaml (ex: sympla)")
    parser.add_argument("--url", help="url para testar evento específico")
    parser.add_argument("--dry-run", action="store_true", help="lista links da página")
    parser.add_argument("--limit", type=int, default=10)
    args = parser.parse_args()

    sites = load_sites_config()

    if not args.site:
        if not args.url:
            raise SystemExit("Use --site sympla --dry-run ou passe --url.")
        html = fetch_html(args.url)
        print(f"OK: baixei {len(html)} caracteres")
        print(html[:300])
        return

    if args.site not in sites:
        raise SystemExit(f"Site '{args.site}' não existe no config/sites.yaml")

    cfg = sites[args.site]
    list_url = pick(cfg, "list_url")
    list_sel = pick(cfg, "list_item_link_selector")

    if args.dry_run:
        if not list_url or not list_sel:
            raise SystemExit("Faltam configurações de lista no YAML.")

        html = fetch_html(list_url)
        links = extract_list_links(html, list_url, list_sel)

        print(f"\n🔎 Lista: {list_url}")
        print(f"Total de links encontrados: {len(links)}")

        print(f"\nPrimeiros {min(args.limit, len(links))} links:")
        for u in links[: args.limit]:
            print(f"- {u}")

        return

    # modo evento individual
    if not args.url:
        raise SystemExit("Faltou --url (url do evento).")

    html = fetch_html(args.url)

    name = extract_text(html, pick(cfg, "event_name_selector", default="h1"))
    date = extract_text(html, pick(cfg, "event_date_selector"))
    org = extract_text(html, pick(cfg, "organizer_selector"))

    print(f"\n📄 Evento: {args.url}")
    print(f"Nome: {name}")
    if date:
        print(f"Data: {date}")
    if org:
        print(f"Organizador: {org}")


if __name__ == "__main__":
    main()
