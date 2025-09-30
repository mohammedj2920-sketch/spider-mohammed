# -*- coding: utf-8 -*-
"""
الزاحف الشبكي (Web Spider) - مشروع بايثون للأمن السيبراني
يجمع الروابط من صفحة ويب واحدة، يصنفها (داخلية/خارجية)، يحفظ النتائج، ويرسم مخططاً بيانياً.
"""
import argparse
import sys
import os
import json
from urllib.parse import urljoin, urlparse
import requests
from bs4 import BeautifulSoup

class WebSpider:
    def __init__(self, url: str):
        self.start_url = url
        self.domain = urlparse(url).netloc
        self.links = []
        self.internal_links = []
        self.external_links = []

    def crawl(self):
        """يجلب الصف]حة ويستخرج الروابط منها مع تصنيفها."""
        try:
            headers = {"User-Agent": "Mozilla/5.0 (compatible; WebSpiderStudent/1.0; +edu)"}
            resp = requests.get(self.start_url, headers=headers, timeout=15)
            resp.raise_for_status()
        except requests.exceptions.MissingSchema:
            raise ValueError("الرابط غير صحيح. تأكد من كتابة http:// أو https://")
        except requests.exceptions.RequestException as e:
            raise RuntimeError(f"تعذر الوصول إلى الموقع: {e}")

        soup = BeautifulSoup(resp.text, "html.parser")

        for a in soup.find_all("a", href=True):
            raw = a["href"].strip()

            # تجاهل الروابط
            if raw.startswith("#") or raw.lower().startswith(("javascript:", "mailto:", "tel:", "data:")):
                continue

            # تحويل الرابط النسبي إلى مطلق
            absolute = urljoin(self.start_url, raw)

            p = urlparse(absolute)
            if p.scheme not in ("http", "https"):
                continue

            if absolute not in self.links:
                self.links.append(absolute)
                if p.netloc == self.domain:
                    self.internal_links.append(absolute)
                else:
                    self.external_links.append(absolute)
        return self.links

    def save(self, path: str, fmt: str = "txt"):
        """يحفظ النتائج في txt أو csv أو json."""
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)

        if fmt == "txt":
            with open(path, "w", encoding="utf-8") as f:
                for link in self.links:
                    f.write(link + "\n")

        elif fmt == "csv":
            import csv
            with open(path, "w", newline="", encoding="utf-8") as f:
                w = csv.writer(f)
                w.writerow(["link", "type"])
                for link in self.links:
                    typ = "internal" if urlparse(link).netloc == self.domain else "external"
                    w.writerow([link, typ])

        elif fmt == "json":
            data = {
                "start_url": self.start_url,
                "counts": {
                    "all": len(self.links),
                    "internal": len(self.internal_links),
                    "external": len(self.external_links)
                },
                "internal": self.internal_links,
                "external": self.external_links,
            }
            with open(path, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        else:
            raise ValueError("صيغة غير مدعومة. استخدم txt أو csv أو json.")
        return path

    def plot(self, show: bool = True, save_path: str | None = None):
        """يرسم مخططاً عمودياً لعدد الروابط الداخلية والخارجية."""
        import matplotlib.pyplot as plt
        labels = ["روابط داخلية", "روابط خارجية"]
        counts = [len(self.internal_links), len(self.external_links)]
        plt.figure()
        plt.bar(labels, counts)
        plt.title("إحصائية الروابط")
        plt.ylabel("عدد الروابط")
        if save_path:
            os.makedirs(os.path.dirname(save_path) or ".", exist_ok=True)
            plt.savefig(save_path, bbox_inches="tight")
        if show:
            plt.show()
        plt.close()

def main():
    parser = argparse.ArgumentParser(
        description="Web Spider: يجمع روابط صفحة ويب واحدة ويحفظها، مع خيار رسم بياني."
    )
    parser.add_argument("url", nargs="?", help="رابط الموقع (مثال: https://books.toscrape.com)")
    parser.add_argument("--out", default="output/output.txt", help="مسار ملف الإخراج")
    parser.add_argument("--format", choices=["txt", "csv", "json"], default="txt", help="صيغة الإخراج")
    parser.add_argument("--plot", action="store_true", help="عرض الرسم البياني")
    parser.add_argument("--save-plot", default="output/links_chart.png", help="مكان حفظ صورة الرسم البياني")
    args = parser.parse_args()

    url = args.url or input("➡️ أدخل رابط الموقع (مثال: https://books.toscrape.com): ").strip()

    spider = WebSpider(url)
    try:
        spider.crawl()
    except Exception as e:
        print(f"❌ خطأ: {e}")
        sys.exit(1)

    print("\n✅ النتائج:")
    print(f"- إجمالي الروابط: {len(spider.links)}")
    print(f"- روابط داخلية: {len(spider.internal_links)}")
    print(f"- روابط خارجية: {len(spider.external_links)}\n")

    for link in spider.links:
        print(link)

    saved_path = spider.save(args.out, fmt=args.format)
    print(f"\n💾 تم الحفظ في: {saved_path} (الصيغة: {args.format})")

    if args.plot:
        spider.plot(show=True, save_path=args.save_plot)
        print(f"🖼️ تم حفظ صورة الرسم البياني (إن وُجد): {args.save_plot}")

if __name__ == "__main__":
    main()