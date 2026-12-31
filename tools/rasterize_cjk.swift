import Foundation
import CoreGraphics
import CoreText
import AppKit

// Usage: swift rasterize_cjk.swift <chars-file> <out-bin>
// Output binary: for each char (sorted by Unicode scalar): u16 code, u8 w, u8 h, then w*h bytes of coverage 0..15.

let args = CommandLine.arguments
guard args.count >= 3 else {
    fputs("usage: rasterize_cjk.swift <chars-file> <out-bin>\n", stderr)
    exit(2)
}
let text = try String(contentsOfFile: args[1], encoding: .utf8)
var chars = Set<UnicodeScalar>()
for s in text.unicodeScalars {
    if s.value >= 0x4E00 && s.value <= 0x9FFF { chars.insert(s) }
    else if s.value >= 0x3000 && s.value <= 0x303F { chars.insert(s) }
    else if s.value >= 0xFF00 && s.value <= 0xFFEF { chars.insert(s) }
    else if s.value >= 0x3400 && s.value <= 0x4DBF { chars.insert(s) }
    else if s.value == 0x00B7 || s.value == 0x2014 || s.value == 0x2018 || s.value == 0x2019 ||
            s.value == 0x201C || s.value == 0x201D || s.value == 0x2026 || s.value == 0x25B6 ||
            s.value == 0x25C0 || s.value == 0x00D7 || s.value == 0x00B0 ||
            (s.value >= 0x2190 && s.value <= 0x21FF) { chars.insert(s) }
}
let sorted = chars.sorted { $0.value < $1.value }

func log(_ s: String) { FileHandle.standardError.write(Data((s + "\n").utf8)) }
let font = CTFontCreateWithName("HiraginoSansGB-W3" as CFString, 18.0, nil)
let ascent = CTFontGetAscent(font)
let descent = CTFontGetDescent(font)
let leading = CTFontGetLeading(font)
log("font=\(CTFontCopyFamilyName(font) ?? "?" as CFString) size=18 ascent=\(ascent) descent=\(descent) leading=\(leading) chars=\(sorted.count)")

let GW = 20, GH = 20
var out = Data()

for ch in sorted {
    let uni: UInt16 = UInt16(ch.value)
    let chars: [UniChar] = [UniChar(ch.value)]
    var glyph: CGGlyph = 0
    let ok = CTFontGetGlyphsForCharacters(font, chars, &glyph, 1)
    var bitmap = [UInt8](repeating: 0, count: GW * GH)
    if ok && glyph != 0 {
        let cs = CGColorSpaceCreateDeviceGray()
        guard let ctx = CGContext(data: &bitmap, width: GW, height: GH, bitsPerComponent: 8,
                                  bytesPerRow: GW, space: cs, bitmapInfo: CGImageAlphaInfo.none.rawValue) else {
            fputs("CGContext failed\n", stderr); exit(4)
        }
        // Draw white glyph on black; flip vertically so row 0 is the top.
        ctx.setFillColor(CGColor(red: 0, green: 0, blue: 0, alpha: 1))
        ctx.fill(CGRect(x: 0, y: 0, width: GW, height: GH))
        ctx.setFillColor(CGColor(red: 1, green: 1, blue: 1, alpha: 1))
        // CGContext's bitmap rows run top-down here; drawing without a vertical flip
        // keeps the glyphs upright when read as row 0 = top.
        let origin = CGPoint(x: 1.0, y: CGFloat(GH) - 2.0 - ascent)
        CTFontDrawGlyphs(font, &glyph, [origin], 1, ctx)
        ctx.flush()
    }
    func ink(_ x: Int, _ y: Int) -> Int { Int(bitmap[y * GW + x]) }
    // Find tight bounds of ink >= 6
    var minX = GW, maxX = -1, minY = GH, maxY = -1
    for y in 0..<GH {
        for x in 0..<GW {
            if ink(x, y) >= 6 {
                if x < minX { minX = x }
                if x > maxX { maxX = x }
                if y < minY { minY = y }
                if y > maxY { maxY = y }
            }
        }
    }
    var rec = Data()
    func put16(_ v: UInt16) { rec.append(UInt8(v & 0xff)); rec.append(UInt8((v >> 8) & 0xff)) }
    put16(uni)
    if maxX < minX {
        rec.append(0); rec.append(0)
    } else {
        let w = maxX - minX + 1, h = maxY - minY + 1
        rec.append(UInt8(w)); rec.append(UInt8(h))
        for y in minY...maxY {
            for x in minX...maxX {
                let v = ink(x, y)
                let q = min(15, (v * 15 + 90) / 180)
                rec.append(UInt8(q))
            }
        }
    }
    out.append(rec)
}

try out.write(to: URL(fileURLWithPath: args[2]))
log("wrote \(sorted.count) glyphs, \(out.count) bytes")
