# EAIFR network map

Checked 2026-11-24 against https://eaifr.ictp.it/about/partnerships/ and https://eaifr.ictp.it/about/our-people/.

The homepage caption records the evidence for each of eight highlighted countries. Only partnerships and visiting affiliations are included; former staff, student origins, event attendees and historical anonymous dots are excluded. Stakeholder corrections removing Ali Hassanali and moving Marcello Musso to former staff take precedence over the old site's roster. Neither is needed to support these countries.

Country polygons: Natural Earth public-domain 1:110m admin-0 countries, https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_110m_admin_0_countries.geojson (local network-world.geojson). SVG uses equirectangular projection: x=(longitude+180)*3, y=(90-latitude)*3. Callouts mark Switzerland approximately at 8.23E/46.82N and Kigali at 30.06E/1.94S; all other shading is country-level, not an asserted city location.

This replaces the unverified legacy dots entirely. Update the caption and SVG together when evidence changes.

## Dotted revision

Rebuilt with build_network_map.py using a Robinson projection and uniform land dots. Eight approximate city locations: Kigali, San Diego, Salamanca, Paris, Lausanne, Rome, Cambridge and Abu Dhabi. Each is supported by the named affiliation in the homepage source list. This is a selection, not a comprehensive network. The earlier country-shading implementation is superseded. SVG and HTML dimensions both use 1200 by 650 with preserved aspect ratio.

## Original-format revision (2026-11-25)

Per Sara: back to the original dotted map, pale single-colour land, dark-green partner dots, gold Kigali with its name, no arrows, no Lausanne label, two-item legend. Supersedes the Robinson rebuild above.

The original markers in world-dots-teal.svg had exact longitudes but equirectangular latitudes on a Mercator land map, so they sat too far north (Kigali in Sudan). build_network_map.py now holds them as longitude/latitude (24 locations, city names inferred from coordinates, unconfirmed) and places them with a Mercator fitted to the land dots: x = 2292 + 13.1·lon, y = 1879 − 770·ln tan(45° + lat/2). The list is the old site's, known to be incomplete; replace PARTNERS once Catherine supplies the partner list.

## Catherine's list (2026-11-27)

Dots now follow Catherine's research collaborations list (23 institutions, 24 locations: IRD and INGV have two each, INSERM and LOMA share Bordeaux). The inferred legacy locations are dropped. Coordinates are city-level. Legend reads "Research collaborations". The same list is seeded as research_collaborations and shown on /research.

## Rotating maps (2026-11-29)

Per Sara (28 Nov), the homepage rotates five maps; set `map_rotation` to false in home.twig to return to the single global map.

1. Research collaborations worldwide: Catherine's list plus Scripps (San Diego) and UC Santa Barbara, added by her on 28 Nov.
2. ICTP partnership: Trieste and Kigali in gold; ICTP-SAIFR (Sao Paulo), ICTP-AP (Beijing) and the Meso-American Institute for Sciences (Chiapas), from https://www.ictp.it/home/partner-institutes. Sara's screenshot of the intended institutions was not available; confirm against it.
3. Africa: the African institutions of the collaborations list, zoomed crop of the world map.
4. Visiting lecturers: home institutions (city level) of the visiting lecturers in seed-eaifr.php.
5. Rwanda: Catherine's tentative Rwanda list (28 Nov). Natural Earth 1:110m outline, so the border is approximate. INES in Musanze, KivuWatt in Karongi, Shema Power Lake Kivu in Rubavu; the others are in Kigali.
