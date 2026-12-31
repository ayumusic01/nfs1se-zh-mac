import Foundation
import CoreGraphics
import CoreText

// usage: render_zh_bitmap.swift <tasks.tsv> <outdir>
// TSV: key \t text \t width \t height \t font_size [ \t font_name ]
// Writes <outdir>/<key>.mask : width*height bytes, row 0 = top, 0..255 ink coverage.

let args = CommandLine.arguments
guard args.count >= 3 else { fputs("usage: render_zh_bitmap.swift tasks.tsv outdir\n", stderr); exit(1) }
let lines = try String(contentsOfFile: args[1], encoding: .utf8).split(separator: "\n", omittingEmptySubsequences: true)
let outdir = args[2]
try FileManager.default.createDirectory(atPath: outdir, withIntermediateDirectories: true)

for line in lines {
    let f = line.split(separator: "\t", omittingEmptySubsequences: false)
    guard f.count >= 5 else { continue }
    let key = String(f[0]), text = String(f[1])
    let w = Int(f[2]) ?? 100, h = Int(f[3]) ?? 24
    var size = CGFloat(Double(f[4]) ?? 16.0)
    let fontName = f.count >= 6 ? String(f[5]) : "HiraginoSansGB-W6"
    guard w > 0, h > 0 else { continue }

    let utf16 = Array(text.utf16)
    var font = CTFontCreateWithName(fontName as CFString, size, nil)
    var glyphs = [CGGlyph](repeating: 0, count: utf16.count)
    var advances = [CGSize](repeating: .zero, count: utf16.count)
    func prepare() {
        CTFontGetGlyphsForCharacters(font, utf16, &glyphs, utf16.count)
        CTFontGetAdvancesForGlyphs(font, .horizontal, &glyphs, &advances, utf16.count)
    }
    prepare()
    var totalW = advances.reduce(0) { $0 + $1.width }
    var ascent = CTFontGetAscent(font), descent = CTFontGetDescent(font)
    while (totalW > CGFloat(w) - 3 || ascent + descent > CGFloat(h) + 3) && size > 7.0 {
        size -= 0.5
        font = CTFontCreateWithName(fontName as CFString, size, nil)
        prepare()
        totalW = advances.reduce(0) { $0 + $1.width }
        ascent = CTFontGetAscent(font); descent = CTFontGetDescent(font)
    }
    var bitmap = [UInt8](repeating: 0, count: w * h)
    let cs = CGColorSpaceCreateDeviceGray()
    guard let ctx = CGContext(data: &bitmap, width: w, height: h, bitsPerComponent: 8,
                              bytesPerRow: w, space: cs, bitmapInfo: CGImageAlphaInfo.none.rawValue) else {
        fputs("context failed for \(key)\n", stderr); continue
    }
    ctx.setFillColor(CGColor(red: 0, green: 0, blue: 0, alpha: 1))
    ctx.fill(CGRect(x: 0, y: 0, width: w, height: h))
    ctx.setFillColor(CGColor(red: 1, green: 1, blue: 1, alpha: 1))
    // CGContext's bitmap rows run top-down: no vertical flip.
    let pad = max(-2.0, (CGFloat(h) - (ascent + descent)) / 2.0)
    let baseY = pad
    var pen = (CGFloat(w) - totalW) / 2.0
    var positions = [CGPoint](repeating: .zero, count: utf16.count)
    for i in 0..<utf16.count {
        positions[i] = CGPoint(x: pen, y: baseY)
        pen += advances[i].width
    }
    CTFontDrawGlyphs(font, &glyphs, &positions, utf16.count, ctx)
    ctx.flush()
    try Data(bitmap).write(to: URL(fileURLWithPath: "\(outdir)/\(key).mask"))
}
