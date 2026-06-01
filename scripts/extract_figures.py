#!/usr/bin/env python3
"""Extract images from PDF and output as base64-encoded HTML <img> tags or raw files."""
import fitz, pathlib, base64, argparse, sys, json

def extract_images(pdf_path, output_dir=None, min_width=200, min_height=100):
    """Extract meaningful images from PDF.
    
    Returns list of dicts: [{page, index, width, height, ext, b64, data}]
    """
    doc = fitz.open(str(pdf_path))
    results = []
    
    for page_num in range(doc.page_count):
        page = doc[page_num]
        images = page.get_images(full=True)
        for img_idx, img_info in enumerate(images):
            xref = img_info[0]
            try:
                base_image = doc.extract_image(xref)
            except Exception:
                continue
            w = base_image['width']
            h = base_image['height']
            ext = base_image['ext']
            data = base_image['image']
            
            # Skip tiny icons/logos
            if w < min_width or h < min_height:
                continue
            
            b64 = base_image.get('b64') or base64.b64encode(data).decode('ascii')
            
            entry = {
                'page': page_num + 1,
                'index': img_idx,
                'width': w,
                'height': h,
                'ext': ext,
                'b64': b64,
                'data': data,
            }
            results.append(entry)
            
            if output_dir:
                out_path = pathlib.Path(output_dir) / f'fig-page{page_num+1}-{img_idx}.{ext}'
                out_path.write_bytes(data)
                entry['file'] = str(out_path)
    
    doc.close()
    return results


def main():
    parser = argparse.ArgumentParser(description='Extract images from PDF for HTML embedding')
    parser.add_argument('pdf', help='PDF file path')
    parser.add_argument('-o', '--output-dir', help='Directory to save image files (optional)')
    parser.add_argument('--html', action='store_true', help='Output HTML <img> tags with base64')
    parser.add_argument('--json', action='store_true', help='Output JSON metadata')
    parser.add_argument('--min-width', type=int, default=200, help='Minimum image width (default 200)')
    parser.add_argument('--min-height', type=int, default=100, help='Minimum image height (default 100)')
    args = parser.parse_args()
    
    results = extract_images(args.pdf, args.output_dir, args.min_width, args.min_height)
    
    if args.html:
        for i, r in enumerate(results):
            label = f'Figure from page {r["page"]}'
            print(f'<div class="figure-img">')
            print(f'  <p class="fig-caption">{label} ({r["width"]}x{r["height"]})</p>')
            print(f'  <img src="data:image/{r["ext"]};base64,{r["b64"]}" alt="{label}" style="max-width:100%;border-radius:8px;box-shadow:0 2px 8px rgba(0,0,0,.1);">')
            print(f'</div>')
    elif args.json:
        meta = []
        for r in results:
            m = {k: v for k, v in r.items() if k not in ('b64', 'data')}
            meta.append(m)
        print(json.dumps(meta, indent=2))
    else:
        for r in results:
            file_info = f' -> {r["file"]}' if 'file' in r else ''
            print(f'Page {r["page"]}, Image {r["index"]}: {r["width"]}x{r["height"]} ({r["ext"]}){file_info}')
        print(f'Total: {len(results)} images')


if __name__ == '__main__':
    main()