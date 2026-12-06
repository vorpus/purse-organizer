# iPhone Duo organizer variant

Separate layout based on the production organizer that the user confirmed
fits and prints excellently. The original production model is preserved.

## Size assumptions

The folded phone sits sideways in the left compartment. The right compartment
is empty. There are no perfume holders, extra floor plates, or front lips.

Apple lists the bare folded phone as 117.8 x 84.1 x 11.3 mm. The last number is
body thickness, not a verified maximum including camera and case. Apple's
Navy Blue case listing does not publish its fitted outside dimensions.
Retailer dimensions around 184 x 155 x 18.2 mm are packaging dimensions and
are not used here.

The user measured the long edge at approximately 123 mm and requested a
124 mm allowance. The current envelope is **124 x 88 x 19 mm**, with rounded
reference corners and the existing 0.6 mm clearance on each side. Height and
depth remain unverified estimates. The divider moves 2 mm right from the
initial version. This is not an Apple specification or a confirmed full fit.
At 1.5 mm from the backing datum, the assumed phone reaches Z20.5, slightly
beyond the unchanged 20 mm side rails; bag closure remains unverified.

Sources:

- [Apple phone specifications](https://www.apple.com/iphone-duo/specs/)
- [Apple device drawing](https://developer.apple.com/download/files/accessories/dimensional-drawings/iphone-duo.pdf)
- [Apple case MKR84ZM/A](https://www.apple.com/shop/product/mkr84zm/a/iphone-duo-case-navy-blue)
- [Retailer packaging dimensions](https://ispace.ge/en/product/apple-case-case-with-magsafe-navy-blue-for-iphone-duo-mkr84zm-a)

## Construction

The original perimeter and side rails are reused without changes. The shared
backing has two large rounded openings. A straight 2 mm center divider reaches
higher than the original divider. Its 22 mm cosine taper has the same shape,
shifted upward so it meets the backing 10 mm below the perimeter's top edge.

The model is one printable body. FRAME and ORGANIZER source collections remain
separate for editing. Hidden ITEMS references are illustrative only.

See README for build and render commands. Preview images come from the actual
CAD; the leather background and navy phone envelope are display references.

## Validation

- One connected, watertight printable body; STL re-import verified.
- Overall 180 x 98.4734 x 20 mm.
- Perimeter vertices and triangulated faces exactly match the proven model.
  Original production builder, Blend, and STL hashes remain unchanged.
- Divider is 2 mm thick, with taper Y16.4734 to Y38.4734. Frame top is
  Y48.4734, giving the requested 10 mm gap.
- The estimated rounded phone proxy clears the model and can move forward
  or upward by 100 mm without collision. This does not establish real case fit.
- Initial 122 mm version Cura reference (not re-sliced for this width change):
  0.2 mm layers, 3 walls, 4 top/bottom layers, 10% cubic, PLA 200/60°C:
  2 h 18 min 20 s, approximately 26.8 g. An everywhere-support diagnostic at
  45° generated zero support paths. Export a fresh printer-specific slice.

To update the case envelope, append `-- --phone-length 124 --phone-height 88
--phone-depth 19` to the build command, replacing the values with measured
dimensions. Use `--confirmed-case` only after physical measurement. Recheck
clearance and render after changing dimensions.
