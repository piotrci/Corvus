# Review Batch: `globe-model-challenge-2026-12-28` (globe-model-challenge)

- **Created:** 2026-12-28
- **Source Staging File:** `/random/peter/Documents/Corvus-FE/globe-model-challenge/`
- **Candidates Compiled:** 100

Approve or reject items using:
```bash
python3 scripts/curate_sets.py decide data/review/globe-model-challenge/globe-model-challenge-2026-12-28.json --id rev-0001 approved
python3 scripts/curate_sets.py merge data/review/globe-model-challenge/globe-model-challenge-2026-12-28.json
```

## `rev-0001` — APPROVED -> MERGED AS `gmc-0001` (score: 98.0/100)

- **Truth 1:** Reference model WGS84 specifies a polar flattening of approximately 0.00335 driven by equatorial rotational bulging.
- **Truth 2:** Deep mantle density anomalies south of India pull sea levels nearly 106 meters below standard smooth geometry.
- **Lie:** Earth's global geoid forms an exact mathematical spheroid lacking regional equipotential bumps or depressions.
- **Explanation:** Earth's geoid is an irregular equipotential surface that deviates by roughly plus or minus 100 meters from the idealized WGS84 ellipsoid because mass is distributed unevenly inside the crust and mantle.
- **Difficulty / Tags:** `hard` / `geodesy, geoid, gravity`
- **Author credit:** `corvus-globe-curator`
- **Sources:** https://oceanservice.noaa.gov/facts/geoid.html, https://en.wikipedia.org/wiki/Geoid
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `3.0` chars)
- **Content reflection:** PASS (meaningful=True, category=True, noNav=True, noTautology=True, noDangling=True)
- **Reviewer notes:** editorialScore=98/100, pairingScore=98.0/100 -> APPROVED (>=95).

## `rev-0002` — APPROVED -> MERGED AS `gmc-0002` (score: 98.0/100)

- **Truth 1:** Newton's shell theorem demonstrates that a uniform spherical crust exerts zero net force on any mass enclosed within its cavity.
- **Truth 2:** Seismic PREM profiles indicate downward attraction peaks near 10.7 meters per second squared atop the outer metallic core.
- **Lie:** Gravitational acceleration increases steadily all the way inward to reach its maximum right at Earth's exact geometric center.
- **Explanation:** Because Earth's core is much denser than the mantle, gravity peaks at the core-mantle boundary (~10.7 m/s²) and then falls toward zero at the exact center where surrounding mass pulls equally in all directions.
- **Difficulty / Tags:** `hard` / `gravity, geophysics, earths-interior`
- **Author credit:** `corvus-globe-curator`
- **Sources:** https://en.wikipedia.org/wiki/Preliminary_reference_Earth_model, https://en.wikipedia.org/wiki/Shell_theorem
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `1.0` chars)
- **Content reflection:** PASS (meaningful=True, category=True, noNav=True, noTautology=True, noDangling=True)
- **Reviewer notes:** editorialScore=98/100, pairingScore=98.0/100 -> APPROVED (>=95).

## `rev-0003` — APPROVED -> MERGED AS `gmc-0095` (score: 97.5/100)

- **Truth 1:** At low orbital altitudes, terrestrial attraction retains nearly eighty-nine percent of its sea-level intensity.
- **Truth 2:** Tangential speed matches radial freefall curvature so a spacecraft drops continuously past the spherical horizon.
- **Lie:** Crew members inside circling laboratories float weightlessly because high-altitude paths escape planetary gravity completely.
- **Explanation:** At the ISS altitude of ~400 km, Earth's gravity is still ~89% as strong as at the surface; astronauts float because both they and the station are in perpetual freefall around the curved Earth.
- **Difficulty / Tags:** `hard` / `gravity, orbital-mechanics, freefall`
- **Author credit:** `corvus-globe-curator`
- **Sources:** https://www.nasa.gov/learning-resources/for-kids-and-students/what-is-microgravity-grades-5-8/, https://en.wikipedia.org/wiki/Weightlessness
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `13.0` chars)
- **Content reflection:** PASS (meaningful=True, category=True, noNav=True, noTautology=True, noDangling=True)
- **Reviewer notes:** editorialScore=94/100, pairingScore=97.5/100 -> HOLD FOR REVIEW (<95). Hard=20/25 (-5: freefall weightlessness is a classic introductory physics misconception despite quantitative 89% g truth), Truths=24/25 (-1: 'low orbital altitudes' slightly broad), Lie=25/25, AntiSpoiler+Cite=25/25.

## `rev-0004` — APPROVED -> MERGED AS `gmc-0003` (score: 98.0/100)

- **Truth 1:** North-south grid lines converge steadily toward rotational axes, shrinking east-west linear spacing proportionally to cosine latitude.
- **Truth 2:** Oblate geometry stretches meridian increments slightly longer near Arctic circles than across equatorial oceans.
- **Lie:** One degree of longitude spans an identical 111-kilometer surface arc along every parallel from the equator to the poles.
- **Explanation:** While a degree of latitude stays close to 111 km everywhere, longitude parallels shrink in radius as cos(latitude), dropping from ~111.3 km at the equator to zero at the poles.
- **Difficulty / Tags:** `hard` / `geodesy, coordinates, oblateness`
- **Author credit:** `corvus-globe-curator`
- **Sources:** https://www.usgs.gov/faqs/how-much-distance-does-a-degree-minute-and-second-cover-your-maps, https://en.wikipedia.org/wiki/Longitude
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `3.0` chars)
- **Content reflection:** PASS (meaningful=True, category=True, noNav=True, noTautology=True, noDangling=True)
- **Reviewer notes:** editorialScore=98/100, pairingScore=98.0/100 -> APPROVED (>=95).

## `rev-0005` — APPROVED -> MERGED AS `gmc-0004` (score: 98.0/100)

- **Truth 1:** Inertial oscillation planes hold steady orientations in distant starlight while planetary spin turns underlying museum tiles.
- **Truth 2:** Precession angular velocity scales directly with the trigonometric sine of geographic latitude and vanishes along the equator.
- **Lie:** Every Foucault pendulum completes a full 360-degree clockwise rotation in exactly twenty-four hours regardless of hemisphere.
- **Explanation:** A Foucault pendulum's apparent precession period equals 24 hours divided by sin(latitude), taking over 24 hours at mid-latitudes, stopping completely at the equator, and turning counterclockwise in the Southern Hemisphere.
- **Difficulty / Tags:** `hard` / `rotational-mechanics, foucault-pendulum, reference-frames`
- **Author credit:** `corvus-globe-curator`
- **Sources:** https://en.wikipedia.org/wiki/Foucault_pendulum, https://www.si.edu/spotlight/foucault-pendulum
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `0.5` chars)
- **Content reflection:** PASS (meaningful=True, category=True, noNav=True, noTautology=True, noDangling=True)
- **Reviewer notes:** editorialScore=98/100, pairingScore=98.0/100 -> APPROVED (>=95).

## `rev-0006` — APPROVED -> MERGED AS `gmc-0005` (score: 98.0/100)

- **Truth 1:** Synoptic cyclones exhibit low Rossby numbers because planetary rotation periods dominate over large-scale storm travel times.
- **Truth 2:** Geostrophic flow balances horizontal pressure gradients against apparent inertial forces so winds blow parallel to isobars.
- **Lie:** Coriolis deflection curves mid-latitude air currents exclusively because air physically drags behind Earth's spinning rocky crust.
- **Explanation:** The Coriolis effect is a purely kinematic inertial deflection observed in a rotating coordinate frame, acting even on frictionless projectiles or upper-tropospheric flows independent of surface drag.
- **Difficulty / Tags:** `hard` / `coriolis, atmospheric-dynamics, rotational-mechanics`
- **Author credit:** `corvus-globe-curator`
- **Sources:** https://oceanservice.noaa.gov/education/tutorial_coriolis/, https://en.wikipedia.org/wiki/Geostrophic_wind
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `6.0` chars)
- **Content reflection:** PASS (meaningful=True, category=True, noNav=True, noTautology=True, noDangling=True)
- **Reviewer notes:** editorialScore=98/100, pairingScore=98.0/100 -> APPROVED (>=95).

## `rev-0007` — APPROVED -> MERGED AS `gmc-0006` (score: 98.0/100)

- **Truth 1:** Oblate mass redistribution accounts for roughly one-third of the pole-to-equator decrease in local terrestrial weight.
- **Truth 2:** Combined spin and flattening lower effective downward pull by approximately half a percent between Arctic sea level and Quito.
- **Lie:** Equatorial surface gravity measures weaker than polar acceleration solely due to outward centrifugal force without any shape effect.
- **Explanation:** Rotational centrifugal acceleration accounts for about two-thirds of the ~0.53% drop in apparent g from poles to equator, while Earth's oblate equatorial bulge contributes the remaining third via greater radial distance.
- **Difficulty / Tags:** `hard` / `gravity, rotational-mechanics, geodesy`
- **Author credit:** `corvus-globe-curator`
- **Sources:** https://en.wikipedia.org/wiki/Gravity_of_Earth, https://www.nist.gov/pml/weights-and-measures
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `10.0` chars)
- **Content reflection:** PASS (meaningful=True, category=True, noNav=True, noTautology=True, noDangling=True)
- **Reviewer notes:** editorialScore=98/100, pairingScore=98.0/100 -> APPROVED (>=95).

## `rev-0008` — APPROVED -> MERGED AS `gmc-0007` (score: 97.3/100)

- **Truth 1:** Moving eastward adds to planetary surface velocity, slightly raising vertical centrifugal lift via the Eötvös effect.
- **Truth 2:** Shipboard bathymetry surveys must log heading and trajectory vectors to strip kinematic biases from seafloor gravity maps.
- **Lie:** Eastbound and westbound ships cruising at identical ocean speeds register identical apparent weights on precision marine gravimeters.
- **Explanation:** Under the Eötvös effect, traveling eastward adds to Earth's rotational tangential speed and increases outward centrifugal acceleration, making eastbound vessels weigh measurably less than identical westbound vessels.
- **Difficulty / Tags:** `hard` / `eotvos-effect, gravimetry, rotational-mechanics`
- **Author credit:** `corvus-globe-curator`
- **Sources:** https://en.wikipedia.org/wiki/E%C3%B6tv%C3%B6s_effect, https://en.wikipedia.org/wiki/Gravimetry
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `13.5` chars)
- **Content reflection:** PASS (meaningful=True, category=True, noNav=True, noTautology=True, noDangling=True)
- **Reviewer notes:** editorialScore=99/100, pairingScore=97.3/100 -> APPROVED (>=95).

## `rev-0009` — APPROVED -> MERGED AS `gmc-0008` (score: 97.8/100)

- **Truth 1:** Coriolis forcing and coastline boundaries twist marine waves into rotary systems circling zero-amplitude amphidromic nodes.
- **Truth 2:** Sun and Moon gravitational gradients align during syzygy every fortnight to amplify spring-range coastal oscillations.
- **Lie:** Ocean high tides crest directly beneath the sub-lunar point everywhere around Earth regardless of continental shelves or basin depth.
- **Explanation:** Because continents block tidal bulges and finite ocean depths limit shallow-water wave speeds, real tides lag significantly behind the Moon and circulate as Kelvin-like waves around amphidromic points.
- **Difficulty / Tags:** `hard` / `tides, oceanography, amphidromic-points`
- **Author credit:** `corvus-globe-curator`
- **Sources:** https://oceanservice.noaa.gov/education/tutorial_tides/, https://en.wikipedia.org/wiki/Amphidromic_point
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `12.5` chars)
- **Content reflection:** PASS (meaningful=True, category=True, noNav=True, noTautology=True, noDangling=True)
- **Reviewer notes:** editorialScore=98/100, pairingScore=97.8/100 -> APPROVED (>=95).

## `rev-0010` — APPROVED -> MERGED AS `gmc-0009` (score: 98.0/100)

- **Truth 1:** Lunar laser ranging reflectors reveal the satellite's semi-major axis expanding by nearly 3.8 centimeters annually.
- **Truth 2:** Marine bottom drag dissipates rotational energy as heat, lengthening terrestrial solar days by about two milliseconds per century.
- **Lie:** Tidal friction transfers planetary spin angular momentum outward by steadily accelerating the Moon's linear orbital velocity.
- **Explanation:** Adding angular momentum to the Moon's orbit boosts its semi-major axis and potential energy, which by Kepler's laws actually reduces its linear orbital speed even as angular momentum rises.
- **Difficulty / Tags:** `hard` / `tides, lunar-recession, angular-momentum`
- **Author credit:** `corvus-globe-curator`
- **Sources:** https://science.nasa.gov/moon/facts/, https://en.wikipedia.org/wiki/Tidal_acceleration
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `2.5` chars)
- **Content reflection:** PASS (meaningful=True, category=True, noNav=True, noTautology=True, noDangling=True)
- **Reviewer notes:** editorialScore=98/100, pairingScore=98.0/100 -> APPROVED (>=95).

## `rev-0011` — APPROVED -> MERGED AS `gmc-0010` (score: 98.0/100)

- **Truth 1:** Barometric scale height governs exponential pressure decay, dropping column compression roughly by e every 8,500 meters.
- **Truth 2:** Hydrogen atoms in the tenuous exosphere follow ballistic trajectories and bleed gradually into interplanetary solar plasma.
- **Lie:** Earth's gaseous atmosphere ends abruptly at the sixty-two-mile Kármán line where air density drops cleanly to an absolute vacuum.
- **Explanation:** The Kármán line is a conventional aeronautics boundary rather than a physical cliff; atmospheric density declines roughly exponentially with altitude and extends thousands of kilometers as the tenuous exosphere.
- **Difficulty / Tags:** `hard` / `atmosphere, scale-height, exosphere`
- **Author credit:** `corvus-globe-curator`
- **Sources:** https://en.wikipedia.org/wiki/Scale_height, https://science.nasa.gov/earth/earth-atmosphere/
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `7.5` chars)
- **Content reflection:** PASS (meaningful=True, category=True, noNav=True, noTautology=True, noDangling=True)
- **Reviewer notes:** editorialScore=97/100, pairingScore=98.0/100 -> APPROVED (>=95).

## `rev-0012` — APPROVED -> MERGED AS `gmc-0011` (score: 98.0/100)

- **Truth 1:** Vertical density gradients increase air's refractive index close to sea level, curving grazing solar rays concave-downward.
- **Truth 2:** Differential optical deflection elevates the Sun's bottom limb more strongly than its upper edge, visibly squashing setting disks vertically.
- **Lie:** Standard atmospheric refraction bends incoming starlight upward so stars near the horizon appear slightly lower than geometric position.
- **Explanation:** Because air grows denser toward the surface, starlight curves downward toward Earth, making celestial objects near the horizon appear roughly 34 arcminutes higher than their true geometric altitude.
- **Difficulty / Tags:** `hard` / `refraction, atmosphere, optics`
- **Author credit:** `corvus-globe-curator`
- **Sources:** https://en.wikipedia.org/wiki/Atmospheric_refraction, https://en.wikipedia.org/wiki/Astronomical_refraction
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `4.0` chars)
- **Content reflection:** PASS (meaningful=True, category=True, noNav=True, noTautology=True, noDangling=True)
- **Reviewer notes:** editorialScore=97/100, pairingScore=98.0/100 -> APPROVED (>=95).

## `rev-0013` — APPROVED -> MERGED AS `gmc-0096` (score: 98.0/100)

- **Truth 1:** Rayleigh scattering efficiency scales inversely with the fourth power of wavelength, stripping violet rays along grazing paths.
- **Truth 2:** Stratospheric ozone Chappuis bands filter yellow-orange light, deepening twilight zenith hues into saturated cobalt shades.
- **Lie:** Sunset skies turn crimson primarily because fine soot and water vapor selectively absorb blue photons like tinted stained glass.
- **Explanation:** Sunsets appear red mainly because sunlight traverses a long atmospheric path where Rayleigh scattering by nitrogen and oxygen molecules diverts short blue wavelengths out of the direct line of sight.
- **Difficulty / Tags:** `hard` / `rayleigh-scattering, optics, atmosphere`
- **Author credit:** `corvus-globe-curator`
- **Sources:** https://spaceplace.nasa.gov/blue-sky/en/, https://en.wikipedia.org/wiki/Rayleigh_scattering
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `3.0` chars)
- **Content reflection:** PASS (meaningful=True, category=True, noNav=True, noTautology=True, noDangling=True)
- **Reviewer notes:** editorialScore=94/100, pairingScore=98.0/100 -> HOLD FOR REVIEW (<95). Hard=21/25 (-4: Rayleigh sunset reddening is standard high-school optics despite Chappuis twilight truth), Truths=25/25, Lie=23/25 (-2: aerosols/soot contribute secondarily to smoky sunsets even though molecular Rayleigh scattering dominates clean skies), AntiSpoiler+Cite=25/25.

## `rev-0014` — APPROVED -> MERGED AS `gmc-0012` (score: 98.0/100)

- **Truth 1:** Polyatomic trace gases absorb outgoing thermal infrared flux and re-emit radiation upward from colder upper tropospheric layers.
- **Truth 2:** Without radiative trapping, Stefan-Boltzmann balance would set global effective emission temperature near 255 kelvins.
- **Lie:** Earth's atmospheric greenhouse effect heats the planet strictly by blocking warm rising air currents beneath a physical lid.
- **Explanation:** Unlike an actual glass greenhouse that suppresses convection, planetary greenhouse warming works radiatively by absorbing surface infrared emission and shifting the effective radiating layer to colder high altitudes.
- **Difficulty / Tags:** `hard` / `greenhouse-effect, radiative-transfer, atmosphere`
- **Author credit:** `corvus-globe-curator`
- **Sources:** https://science.nasa.gov/climate-change/faq/what-is-the-greenhouse-effect/, https://en.wikipedia.org/wiki/Greenhouse_effect
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `1.0` chars)
- **Content reflection:** PASS (meaningful=True, category=True, noNav=True, noTautology=True, noDangling=True)
- **Reviewer notes:** editorialScore=97/100, pairingScore=98.0/100 -> APPROVED (>=95).

## `rev-0015` — APPROVED -> MERGED AS `gmc-0013` (score: 95.3/100)

- **Truth 1:** Spherical tangent geometry forces viewing range to scale with the square root of viewer altitude.
- **Truth 2:** Standard terrestrial refraction extends optical reach by roughly eight percent, matching an effective 7/6 curvature radius.
- **Lie:** Geometric distance to an unobstructed sea horizon increases strictly linearly with an observer's vertical elevation above water.
- **Explanation:** By the Pythagorean theorem on a sphere, geometric horizon distance grows with the square root of observer height (roughly 3.57 times sqrt(h in meters) km), so quadrupling height only doubles the distance.
- **Difficulty / Tags:** `hard` / `geodesy, horizon, refraction`
- **Author credit:** `corvus-globe-curator`
- **Sources:** https://en.wikipedia.org/wiki/Horizon, https://en.wikipedia.org/wiki/Terrestrial_refraction
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `18.0` chars)
- **Content reflection:** PASS (meaningful=True, category=True, noNav=True, noTautology=True, noDangling=True)
- **Reviewer notes:** editorialScore=96/100, pairingScore=95.3/100 -> APPROVED (>=95).

## `rev-0016` — APPROVED -> MERGED AS `gmc-0014` (score: 98.0/100)

- **Truth 1:** Measuring gnomon noon tilts across three or more separated latitudes breaks flat-ground trigonometry with nearby light sources.
- **Truth 2:** Clairaut's theorem links planetary flattening mathematically to surface gravity gradients between equatorial and polar sites.
- **Lie:** Eratosthenes rigorously eliminated every planar local-sun hypothesis using solely his famous two-city shadow angle ratio.
- **Explanation:** Two shadow measurements alone can be fitted by either a sphere under parallel rays or a flat plane under a close Sun; three or more collinear latitude measurements are needed to reject the flat-plane model.
- **Difficulty / Tags:** `hard` / `geodesy, eratosthenes, clairauts-theorem`
- **Author credit:** `corvus-globe-curator`
- **Sources:** https://en.wikipedia.org/wiki/History_of_geodesy, https://en.wikipedia.org/wiki/Clairaut%27s_theorem_(gravity)
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `5.0` chars)
- **Content reflection:** PASS (meaningful=True, category=True, noNav=True, noTautology=True, noDangling=True)
- **Reviewer notes:** editorialScore=99/100, pairingScore=98.0/100 -> APPROVED (>=95).

## `rev-0017` — APPROVED -> MERGED AS `gmc-0015` (score: 98.0/100)

- **Truth 1:** Friedrich Bessel achieved the first confirmed heliocentric distance measurement in 1838 by tracking binary system 61 Cygni.
- **Truth 2:** One parsec defines the baseline separation at which a single astronomical unit subtends an angle of exactly one arcsecond.
- **Lie:** Annual trigonometric parallax causes every nearby star to trace an identical straight line perpendicular to Earth's ecliptic plane.
- **Explanation:** Parallax projects Earth's orbital ellipse onto the sky, so stars at high ecliptic latitudes trace nearly circular ellipses while only stars lying directly on the ecliptic plane oscillate along straight lines.
- **Difficulty / Tags:** `hard` / `parallax, heliocentrism, astrometry`
- **Author credit:** `corvus-globe-curator`
- **Sources:** https://en.wikipedia.org/wiki/Stellar_parallax, https://en.wikipedia.org/wiki/Parsec
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `8.5` chars)
- **Content reflection:** PASS (meaningful=True, category=True, noNav=True, noTautology=True, noDangling=True)
- **Reviewer notes:** editorialScore=98/100, pairingScore=98.0/100 -> APPROVED (>=95).

## `rev-0018` — APPROVED -> MERGED AS `gmc-0016` (score: 98.0/100)

- **Truth 1:** James Bradley deduced in 1728 that orbital velocity tilts incoming starlight with a 20.5-arcsecond semi-major amplitude.
- **Truth 2:** Finite light speed combines vectorially with terrestrial motion around the Sun, shifting apparent coordinates regardless of depth.
- **Lie:** Annual stellar aberration scales inversely with a star's distance in exactly the same manner as trigonometric parallax.
- **Explanation:** Unlike parallax, which shrinks inversely with distance, stellar aberration depends only on the ratio of Earth's orbital speed to light speed (v/c), shifting all stars equally regardless of how far away they lie.
- **Difficulty / Tags:** `hard` / `aberration-of-light, heliocentrism, astrometry`
- **Author credit:** `corvus-globe-curator`
- **Sources:** https://en.wikipedia.org/wiki/Aberration_(astronomy), https://en.wikipedia.org/wiki/James_Bradley
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `6.0` chars)
- **Content reflection:** PASS (meaningful=True, category=True, noNav=True, noTautology=True, noDangling=True)
- **Reviewer notes:** editorialScore=99/100, pairingScore=98.0/100 -> APPROVED (>=95).

## `rev-0019` — APPROVED -> MERGED AS `gmc-0017` (score: 98.0/100)

- **Truth 1:** Inner planets lap outer neighbors near opposition, creating an optical projection loop against background constellations.
- **Truth 2:** Ptolemaic epicycles reproduced angular sky positions geometrically yet lacked any coherent dynamical force law.
- **Lie:** Apparent retrograde motion happens when Mars physically decelerates and reverses travel along its heliocentric ellipse.
- **Explanation:** Mars continues moving prograde around the Sun at all times; it only appears to drift backward against distant stars when faster-moving Earth overtakes it on the inside orbital lane.
- **Difficulty / Tags:** `hard` / `retrograde-motion, heliocentrism, planetary-orbits`
- **Author credit:** `corvus-globe-curator`
- **Sources:** https://en.wikipedia.org/wiki/Apparent_retrograde_motion, https://en.wikipedia.org/wiki/Deferent_and_epicycle
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `3.0` chars)
- **Content reflection:** PASS (meaningful=True, category=True, noNav=True, noTautology=True, noDangling=True)
- **Reviewer notes:** editorialScore=96/100, pairingScore=98.0/100 -> APPROVED (>=95).

## `rev-0020` — APPROVED -> MERGED AS `gmc-0018` (score: 97.1/100)

- **Truth 1:** Venus shrinks nearly sixfold in apparent angular diameter as it moves from inferior conjunction to full illumination behind the Sun.
- **Truth 2:** Tycho Brahe's geo-heliocentric hybrid reproduced Venusian crescents identically, leaving only dynamics and aberration to break degeneracy.
- **Lie:** Galileo's telescope confirmed heliocentrism because Mars exhibits every shape from slender sickle to completely lit disk.
- **Explanation:** Because Mars orbits outside Earth's path, it always appears full or gibbous from Earth; it was Venus's complete crescent-to-full phase cycle that disproved the purely geocentric Ptolemaic arrangement.
- **Difficulty / Tags:** `hard` / `heliocentrism, venus-phases, astronomy-history`
- **Author credit:** `corvus-globe-curator`
- **Sources:** https://en.wikipedia.org/wiki/Phases_of_Venus, https://en.wikipedia.org/wiki/Tychonic_system
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `14.0` chars)
- **Content reflection:** PASS (meaningful=True, category=True, noNav=True, noTautology=True, noDangling=True)
- **Reviewer notes:** editorialScore=98/100, pairingScore=97.1/100 -> APPROVED (>=95).

## `rev-0021` — APPROVED -> MERGED AS `gmc-0019` (score: 98.0/100)

- **Truth 1:** Eccentricity parameters quantify the offset displacement between a gravitational focus and the trajectory midpoint.
- **Truth 2:** Earth reaches perihelion roughly two weeks after December solstice, moving fastest near 30.3 kilometers per second.
- **Lie:** Kepler's first law positions the Sun squarely at the geometric center of every planet's elliptical orbit.
- **Explanation:** Kepler's first law places the Sun at one of the two foci of each planetary ellipse, not at its geometric center, producing distinct perihelion and aphelion distances.
- **Difficulty / Tags:** `hard` / `keplers-laws, orbital-mechanics, ellipses`
- **Author credit:** `corvus-globe-curator`
- **Sources:** https://science.nasa.gov/resource/orbits-and-keplers-laws/, https://en.wikipedia.org/wiki/Kepler%27s_laws_of_planetary_motion
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `10.0` chars)
- **Content reflection:** PASS (meaningful=True, category=True, noNav=True, noTautology=True, noDangling=True)
- **Reviewer notes:** editorialScore=96/100, pairingScore=98.0/100 -> APPROVED (>=95).

## `rev-0022` — APPROVED -> MERGED AS `gmc-0020` (score: 98.0/100)

- **Truth 1:** Central gravity exerts zero torque, keeping specific angular momentum conserved throughout every closed orbit.
- **Truth 2:** Radius vectors sweep out identical geometric areas across equal elapsed time intervals anywhere around an ellipse.
- **Lie:** Planets maintain constant linear speed along elliptical paths even while radial distance to their host star fluctuates.
- **Explanation:** By Kepler's second law (conservation of angular momentum), orbital speed must increase near perihelion and slow down near aphelion so the radius vector sweeps equal areas in equal times.
- **Difficulty / Tags:** `hard` / `keplers-laws, angular-momentum, orbital-mechanics`
- **Author credit:** `corvus-globe-curator`
- **Sources:** https://en.wikipedia.org/wiki/Kepler%27s_laws_of_planetary_motion, https://science.nasa.gov/resource/orbits-and-keplers-laws/
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `7.0` chars)
- **Content reflection:** PASS (meaningful=True, category=True, noNav=True, noTautology=True, noDangling=True)
- **Reviewer notes:** editorialScore=96/100, pairingScore=98.0/100 -> APPROVED (>=95).

## `rev-0023` — APPROVED -> MERGED AS `gmc-0021` (score: 98.0/100)

- **Truth 1:** Newtonian dynamics modifies Kepler's harmonic ratio by dividing inversely through the summed two-body mass.
- **Truth 2:** Astronomers weigh distant exoplanets by combining transit timing periods with Doppler radial-velocity amplitudes.
- **Lie:** Planetary year squared scales directly with mean orbital radius cubed regardless of how heavy the central star is.
- **Explanation:** In Newton's generalization of Kepler's third law, P² = 4π²a³ / G(M₁ + M₂), so the proportionality constant depends inversely on the combined mass of the star and orbiting body.
- **Difficulty / Tags:** `hard` / `keplers-laws, exoplanets, orbital-mechanics`
- **Author credit:** `corvus-globe-curator`
- **Sources:** https://en.wikipedia.org/wiki/Orbital_period, https://science.nasa.gov/exoplanets/how-we-find-and-characterize/
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `4.0` chars)
- **Content reflection:** PASS (meaningful=True, category=True, noNav=True, noTautology=True, noDangling=True)
- **Reviewer notes:** editorialScore=97/100, pairingScore=98.0/100 -> APPROVED (>=95).

## `rev-0024` — APPROVED -> MERGED AS `gmc-0022` (score: 98.0/100)

- **Truth 1:** Vis-viva conservation forces higher concentric trajectories to travel at slower tangential velocities than inner paths.
- **Truth 2:** Hohmann transfers use two prograde burns: first raising apogee, then circularizing half a revolution later.
- **Lie:** Firing thrusters forward in circular low orbit lifts a spacecraft directly into a higher circle without changing speed.
- **Explanation:** A single forward burn transforms a circular orbit into an ellipse peaking higher on the opposite side; reaching a higher circular orbit requires a second burn at apogee, resulting in a lower final orbital speed.
- **Difficulty / Tags:** `hard` / `orbital-mechanics, hohmann-transfer, spaceflight`
- **Author credit:** `corvus-globe-curator`
- **Sources:** https://en.wikipedia.org/wiki/Hohmann_transfer_orbit, https://en.wikipedia.org/wiki/Vis-viva_equation
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `6.0` chars)
- **Content reflection:** PASS (meaningful=True, category=True, noNav=True, noTautology=True, noDangling=True)
- **Reviewer notes:** editorialScore=98/100, pairingScore=98.0/100 -> APPROVED (>=95).

## `rev-0025` — APPROVED -> MERGED AS `gmc-0023` (score: 97.8/100)

- **Truth 1:** Jupiter's huge mass shifts the Jovian-solar barycenter slightly beyond the photosphere.
- **Truth 2:** Astrometric observatories like Gaia detect hidden companions by charting tiny cyclic stellar paths across the sky.
- **Lie:** Every planet orbits the Sun's stationary geometric center without imparting any reflex wobble to the star itself.
- **Explanation:** Two gravitationally bound bodies both orbit their shared center of mass (barycenter); Jupiter alone pulls the Sun's barycenter just outside the solar surface.
- **Difficulty / Tags:** `hard` / `barycenter, astrometry, orbital-mechanics`
- **Author credit:** `corvus-globe-curator`
- **Sources:** https://spaceplace.nasa.gov/barycenter/en/, https://en.wikipedia.org/wiki/Barycenter
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `12.5` chars)
- **Content reflection:** PASS (meaningful=True, category=True, noNav=True, noTautology=True, noDangling=True)
- **Reviewer notes:** editorialScore=97/100, pairingScore=97.8/100 -> APPROVED (>=95).

## `rev-0026` — APPROVED -> MERGED AS `gmc-0024` (score: 95.8/100)

- **Truth 1:** Inclined geosynchronous relays trace figure-eight analemma loops across local skies instead of staying fixed.
- **Truth 2:** True geostationary stations match Earth's sidereal rotation period strictly along the equatorial plane.
- **Lie:** Any spacecraft orbiting at 35,786 kilometers altitude hovers motionless above a single ground longitude regardless of tilt.
- **Explanation:** Matching Earth's sidereal day at 35,786 km altitude produces a geosynchronous orbit, but zero inclination over the equator is additionally required to eliminate north-south analemma drift.
- **Difficulty / Tags:** `hard` / `geostationary-orbit, satellites, orbital-mechanics`
- **Author credit:** `corvus-globe-curator`
- **Sources:** https://en.wikipedia.org/wiki/Geostationary_orbit, https://earthobservatory.nasa.gov/features/OrbitsCatalog
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `17.0` chars)
- **Content reflection:** PASS (meaningful=True, category=True, noNav=True, noTautology=True, noDangling=True)
- **Reviewer notes:** editorialScore=97/100, pairingScore=95.8/100 -> APPROVED (>=95).

## `rev-0027` — APPROVED -> MERGED AS `gmc-0025` (score: 97.1/100)

- **Truth 1:** Slingshot maneuvers steal tiny fractions of a host world's orbital momentum through Sun-frame vector addition.
- **Truth 2:** Rocket burns executed deepest inside a potential well maximize propulsive kinetic yield via the Oberth effect.
- **Lie:** Spacecraft gain net heliocentric energy during planetary flybys purely from falling down and climbing out of static gravity.
- **Explanation:** In a planet's own rest frame, an unpowered flyby preserves speed symmetrically; net heliocentric acceleration occurs only because the planet itself moves around the Sun, transferring orbital momentum during deflection.
- **Difficulty / Tags:** `hard` / `gravity-assist, oberth-effect, orbital-mechanics`
- **Author credit:** `corvus-globe-curator`
- **Sources:** https://science.nasa.gov/learn/basics-of-space-flight/chapter4-1/, https://en.wikipedia.org/wiki/Gravity_assist
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `14.0` chars)
- **Content reflection:** PASS (meaningful=True, category=True, noNav=True, noTautology=True, noDangling=True)
- **Reviewer notes:** editorialScore=98/100, pairingScore=97.1/100 -> APPROVED (>=95).

## `rev-0028` — APPROVED -> MERGED AS `gmc-0097` (score: 96.4/100)

- **Truth 1:** Obliquity angles solar rays obliquely across winter hemispheres, spreading identical flux over broader surface areas.
- **Truth 2:** Oceanic thermal inertia delays warmest summer afternoons several weeks past the June solstice.
- **Lie:** Seasonal warming happens primarily because Earth's orbital distance to the Sun swings by roughly twenty percent annually.
- **Explanation:** Earth's distance from the Sun varies by only ~3.3% (about 6.7% in irradiance) over the year; seasons are driven by the 23.4-degree axial tilt altering solar elevation angle and daylight duration.
- **Difficulty / Tags:** `hard` / `seasons, axial-tilt, insolation`
- **Author credit:** `corvus-globe-curator`
- **Sources:** https://spaceplace.nasa.gov/seasons/en/, https://en.wikipedia.org/wiki/Season
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `15.5` chars)
- **Content reflection:** PASS (meaningful=True, category=True, noNav=True, noTautology=True, noDangling=True)
- **Reviewer notes:** editorialScore=93/100, pairingScore=96.4/100 -> HOLD FOR REVIEW (<95). Hard=19/25 (-6: distance-vs-tilt seasons myth is an introductory astronomy staple), Truths=24/25 (-1: 'warmest summer afternoons' is slightly colloquial for seasonal temperature lag), Lie=25/25, AntiSpoiler+Cite=25/25.

## `rev-0029` — APPROVED -> MERGED AS `gmc-0026` (score: 98.0/100)

- **Truth 1:** Axial obliquity and elliptical speed asymmetry combine to form the sixteen-minute swings of the equation of time.
- **Truth 2:** Photographing midday solar positions across twelve months traces an asymmetric figure-eight analemma curve.
- **Lie:** Well-aligned sundials match civil clock noon every single day once corrected strictly for the observer's longitude.
- **Explanation:** Even on a standard meridian, true solar noon shifts by up to 16 minutes ahead or behind mean clock noon across the year because of Earth's 23.4-degree axial tilt and orbital eccentricity.
- **Difficulty / Tags:** `hard` / `analemma, equation-of-time, timekeeping`
- **Author credit:** `corvus-globe-curator`
- **Sources:** https://en.wikipedia.org/wiki/Equation_of_time, https://en.wikipedia.org/wiki/Analemma
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `5.0` chars)
- **Content reflection:** PASS (meaningful=True, category=True, noNav=True, noTautology=True, noDangling=True)
- **Reviewer notes:** editorialScore=98/100, pairingScore=98.0/100 -> APPROVED (>=95).

## `rev-0030` — APPROVED -> MERGED AS `gmc-0027` (score: 98.0/100)

- **Truth 1:** Lunisolar gravitational torque on the equatorial bulge swings the spin pole around a steady 23.4-degree cone.
- **Truth 2:** Backward drift of the vernal equinox causes the tropical calendar year to finish twenty minutes ahead of one sidereal orbit.
- **Lie:** Earth's 25,772-year axial precession flips the tilt angle back and forth by forty-seven degrees every cycle.
- **Explanation:** Axial precession sweeps Earth's spin axis around a cone of nearly constant ~23.4-degree radius (47-degree full cone diameter) without flipping the planet; true obliquity only oscillates between 22.1 and 24.5 degrees.
- **Difficulty / Tags:** `hard` / `axial-precession, equinoxes, rotational-mechanics`
- **Author credit:** `corvus-globe-curator`
- **Sources:** https://en.wikipedia.org/wiki/Axial_precession, https://science.nasa.gov/science-research/earth-science/milankovitch-orbital-cycles-and-their-role-in-earths-climate/
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `8.5` chars)
- **Content reflection:** PASS (meaningful=True, category=True, noNav=True, noTautology=True, noDangling=True)
- **Reviewer notes:** editorialScore=98/100, pairingScore=98.0/100 -> APPROVED (>=95).

## `rev-0031` — APPROVED -> MERGED AS `gmc-0028` (score: 96.9/100)

- **Truth 1:** Obliquity oscillates between 22.1 and 24.5 degrees every 41,000 years, redistributing polar summer sunlight.
- **Truth 2:** Ice-albedo feedback amplifies tiny high-latitude insolation changes into continental glaciation cycles.
- **Lie:** Milankovitch orbital shifts vary Earth's total annual solar energy income by over thirty percent between glacial epochs.
- **Explanation:** Milankovitch eccentricity changes alter total annual global insolation by less than 0.2 percent; they trigger ice ages primarily by redistributing summer sunlight across northern high latitudes where ice sheets grow.
- **Difficulty / Tags:** `hard` / `milankovitch-cycles, climate-physics, orbital-mechanics`
- **Author credit:** `corvus-globe-curator`
- **Sources:** https://en.wikipedia.org/wiki/Milankovitch_cycles, https://climate.nasa.gov/news/2948/milankovitch-orbital-cycles-and-their-role-in-earths-climate/
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `14.5` chars)
- **Content reflection:** PASS (meaningful=True, category=True, noNav=True, noTautology=True, noDangling=True)
- **Reviewer notes:** editorialScore=98/100, pairingScore=96.9/100 -> APPROVED (>=95).

## `rev-0032` — APPROVED -> MERGED AS `gmc-0029` (score: 98.0/100)

- **Truth 1:** Prograde revolution shifts the Sun nearly one degree eastward daily, setting stellar return periods at 23.93 hours.
- **Truth 2:** Irregular core coupling and lunar braking force international timekeepers to insert occasional UTC leap seconds.
- **Lie:** One sidereal rotation takes four minutes longer than a mean solar day because planetary spin outpaces orbital motion.
- **Explanation:** A sidereal day (~23h 56m 4s) is roughly four minutes shorter than a 24-hour mean solar day because Earth must rotate an extra degree after completing one inertial turn to face the Sun again.
- **Difficulty / Tags:** `hard` / `sidereal-day, timekeeping, rotational-mechanics`
- **Author credit:** `corvus-globe-curator`
- **Sources:** https://en.wikipedia.org/wiki/Sidereal_time, https://www.nist.gov/pml/time-and-frequency-division/time-realization/leap-seconds
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `3.5` chars)
- **Content reflection:** PASS (meaningful=True, category=True, noNav=True, noTautology=True, noDangling=True)
- **Reviewer notes:** editorialScore=97/100, pairingScore=98.0/100 -> APPROVED (>=95).

## `rev-0033` — APPROVED -> MERGED AS `gmc-0030` (score: 98.0/100)

- **Truth 1:** Earth's satellite follows a path tilted 5.14 degrees, restricting alignments to brief nodal crossing windows.
- **Truth 2:** Matching synodic, anomalistic, and draconic months restores nearly identical shadow tracks once per 18-year Saros cycle.
- **Lie:** Solar and lunar eclipses occur every new and full moon because both orbits sit strictly inside one flat ecliptic plane.
- **Explanation:** Because the Moon's orbital plane is tilted 5.14 degrees to the ecliptic, its shadow usually passes above or below Earth unless syzygy coincides with a lunar node.
- **Difficulty / Tags:** `hard` / `eclipses, saros-cycle, orbital-mechanics`
- **Author credit:** `corvus-globe-curator`
- **Sources:** https://eclipse.gsfc.nasa.gov/SEsaros/SEsaros.html, https://en.wikipedia.org/wiki/Saros_(astronomy)
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `4.5` chars)
- **Content reflection:** PASS (meaningful=True, category=True, noNav=True, noTautology=True, noDangling=True)
- **Reviewer notes:** editorialScore=97/100, pairingScore=98.0/100 -> APPROVED (>=95).

## `rev-0034` — APPROVED -> MERGED AS `gmc-0031` (score: 98.0/100)

- **Truth 1:** Long-wavelength copper sunlight bends inward through Earth's lower air shell to illuminate the umbral shadow cone.
- **Truth 2:** Penumbral outer fringes leave only subtle shading across bright craters before deep core immersion begins.
- **Lie:** Total lunar eclipses plunge the Moon into pitch-black darkness because terrestrial rock blocks every solar photon.
- **Explanation:** During totality, Earth's atmosphere refracts sunlight around the limb into the umbra while Rayleigh scattering strips short blue wavelengths, bathing the eclipsed Moon in coppery red light.
- **Difficulty / Tags:** `hard` / `lunar-eclipse, umbra, refraction`
- **Author credit:** `corvus-globe-curator`
- **Sources:** https://science.nasa.gov/eclipses/lunar-eclipses/, https://en.wikipedia.org/wiki/Lunar_eclipse
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `4.0` chars)
- **Content reflection:** PASS (meaningful=True, category=True, noNav=True, noTautology=True, noDangling=True)
- **Reviewer notes:** editorialScore=96/100, pairingScore=98.0/100 -> APPROVED (>=95).

## `rev-0035` — APPROVED -> MERGED AS `gmc-0032` (score: 98.0/100)

- **Truth 1:** Apogee alignments shrink lunar visual width below the Sun's bright rim, leaving a blazing annular ring of fire.
- **Truth 2:** Complete photospheric blocking lasts briefly along narrow tracks, revealing the tenuous million-kelvin outer corona.
- **Lie:** Central solar eclipses always produce total darkness because the Moon keeps an unchanging apparent angular diameter.
- **Explanation:** The Moon's elliptical orbit varies its apparent angular size between roughly 29.4 and 33.5 arcminutes; when a central eclipse happens near apogee, the smaller disk leaves an annular ring visible.
- **Difficulty / Tags:** `hard` / `solar-eclipse, annular-eclipse, corona`
- **Author credit:** `corvus-globe-curator`
- **Sources:** https://science.nasa.gov/eclipses/types/, https://en.wikipedia.org/wiki/Solar_eclipse
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `2.5` chars)
- **Content reflection:** PASS (meaningful=True, category=True, noNav=True, noTautology=True, noDangling=True)
- **Reviewer notes:** editorialScore=97/100, pairingScore=98.0/100 -> APPROVED (>=95).

## `rev-0036` — APPROVED -> MERGED AS `gmc-0098` (score: 98.0/100)

- **Truth 1:** Phase angles depend solely on three-body Sun-observer geometry, leaving half the spherical satellite always illuminated.
- **Truth 2:** Oblique rays grazing the day-night terminator cast sharp crater relief visible through backyard binoculars.
- **Lie:** Monthly lunar crescents appear because Earth's curved shadow sweeps gradually across the Moon's sunlit face.
- **Explanation:** Lunar phases result from our changing viewing angle on the Moon's perpetually half-lit sphere as it orbits Earth; Earth's shadow falls on the Moon only during relatively rare lunar eclipses.
- **Difficulty / Tags:** `hard` / `moon-phases, geometry, astronomy`
- **Author credit:** `corvus-globe-curator`
- **Sources:** https://science.nasa.gov/moon/moon-phases/, https://en.wikipedia.org/wiki/Lunar_phase
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `5.5` chars)
- **Content reflection:** PASS (meaningful=True, category=True, noNav=True, noTautology=True, noDangling=True)
- **Reviewer notes:** editorialScore=94/100, pairingScore=98.0/100 -> HOLD FOR REVIEW (<95). Hard=19/25 (-6: Earth's-shadow lunar phases misconception is introductory astronomy), Truths=25/25, Lie=25/25, AntiSpoiler+Cite=25/25.

## `rev-0037` — APPROVED -> MERGED AS `gmc-0033` (score: 98.0/100)

- **Truth 1:** Elliptical orbital speed variations outpace steady axial spin, exposing eastern and western limbs through longitudinal libration.
- **Truth 2:** Roughly 6.7 degrees of polar tilt nod north and south caps inward, bringing cumulative visible terrain near 59 percent.
- **Lie:** Synchronous tidal locking permanently restricts terrestrial telescopes to viewing exactly half of the lunar globe.
- **Explanation:** Although the Moon is tidally locked, eccentricity (longitudinal libration), orbital inclination (latitudinal libration), and Earth's radius (diurnal libration) allow observers to see ~59% of its surface over time.
- **Difficulty / Tags:** `hard` / `libration, tidal-locking, moon`
- **Author credit:** `corvus-globe-curator`
- **Sources:** https://en.wikipedia.org/wiki/Libration, https://svs.gsfc.nasa.gov/4993/
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `10.0` chars)
- **Content reflection:** PASS (meaningful=True, category=True, noNav=True, noTautology=True, noDangling=True)
- **Reviewer notes:** editorialScore=98/100, pairingScore=98.0/100 -> APPROVED (>=95).

## `rev-0038` — APPROVED -> MERGED AS `gmc-0034` (score: 97.1/100)

- **Truth 1:** Positive Gaussian curvature adds spherical excess proportional to enclosed area divided by squared planetary radius.
- **Truth 2:** Legendre's theorem corrects small arc networks by subtracting one-third of the angular surplus equally from each vertex.
- **Lie:** Continental geodetic triangles surveyed across curved terrain still obey planar Euclidean geometry with angles totaling 180 degrees.
- **Explanation:** On a positively curved sphere, the interior angles of a geodesic triangle always exceed 180 degrees by an amount (spherical excess) equal to the enclosed surface area divided by R².
- **Difficulty / Tags:** `hard` / `geodesy, spherical-geometry, curvature`
- **Author credit:** `corvus-globe-curator`
- **Sources:** https://en.wikipedia.org/wiki/Spherical_trigonometry, https://en.wikipedia.org/wiki/Legendre%27s_theorem_on_spherical_triangles
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `14.0` chars)
- **Content reflection:** PASS (meaningful=True, category=True, noNav=True, noTautology=True, noDangling=True)
- **Reviewer notes:** editorialScore=99/100, pairingScore=97.1/100 -> APPROVED (>=95).

## `rev-0039` — APPROVED -> MERGED AS `gmc-0035` (score: 98.0/100)

- **Truth 1:** Conformal cylindrical wrapping exaggerates polar territory sizes proportionally to secant-squared latitude.
- **Truth 2:** Gauss's Theorema Egregium proves flat sheets cannot unfold a spherical shell without introducing metric distortion.
- **Lie:** Standard Mercator world charts preserve accurate compass bearings alongside exact continental surface areas simultaneously.
- **Explanation:** By Gauss's Theorema Egregium, no flat map of a curved sphere can preserve both angles and areas; the conformal Mercator projection keeps local bearings true at the expense of inflating high-latitude areas by sec²(latitude).
- **Difficulty / Tags:** `hard` / `cartography, mercator-projection, differential-geometry`
- **Author credit:** `corvus-globe-curator`
- **Sources:** https://en.wikipedia.org/wiki/Mercator_projection, https://en.wikipedia.org/wiki/Theorema_Egregium
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `12.0` chars)
- **Content reflection:** PASS (meaningful=True, category=True, noNav=True, noTautology=True, noDangling=True)
- **Reviewer notes:** editorialScore=98/100, pairingScore=98.0/100 -> APPROVED (>=95).

## `rev-0040` — APPROVED -> MERGED AS `gmc-0036` (score: 97.8/100)

- **Truth 1:** Geodesic great-circle arcs minimize travel length yet require continuous bearing adjustments outside equatorial or meridian paths.
- **Truth 2:** Oblate spheroids follow Clairaut's relation, keeping parallel radius times azimuth sine invariant along optimal trajectories.
- **Lie:** Constant-heading rhumb lines trace the shortest surface distance between transoceanic harbors on a spherical globe.
- **Explanation:** Except along the equator or meridians, a constant-compass rhumb line spirals across parallels and is longer than the geodesic great-circle arc connecting two harbors.
- **Difficulty / Tags:** `hard` / `geodesy, great-circle, navigation`
- **Author credit:** `corvus-globe-curator`
- **Sources:** https://en.wikipedia.org/wiki/Great-circle_distance, https://en.wikipedia.org/wiki/Rhumb_line
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `12.5` chars)
- **Content reflection:** PASS (meaningful=True, category=True, noNav=True, noTautology=True, noDangling=True)
- **Reviewer notes:** editorialScore=99/100, pairingScore=97.8/100 -> APPROVED (>=95).

## `rev-0041` — APPROVED -> MERGED AS `gmc-0037` (score: 98.0/100)

- **Truth 1:** Planetary spin fractures meridional flow into three distinct Hadley, Ferrel, and Polar overturning cells per hemisphere.
- **Truth 2:** Steep mid-latitude thermal gradients drive meandering Rossby waves along upper-level westerly jet streams.
- **Lie:** Earth's troposphere circulates within a single unbroken convection loop carrying warm air straight from equator to poles.
- **Explanation:** While a slowly rotating world could sustain one pole-to-equator Hadley cell, Earth's rapid rotation deflects poleward flow and breaks each hemisphere into three main circulation cells.
- **Difficulty / Tags:** `hard` / `atmospheric-circulation, hadley-cell, rossby-waves`
- **Author credit:** `corvus-globe-curator`
- **Sources:** https://www.weather.gov/jetstream/global, https://en.wikipedia.org/wiki/Atmospheric_circulation
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `8.0` chars)
- **Content reflection:** PASS (meaningful=True, category=True, noNav=True, noTautology=True, noDangling=True)
- **Reviewer notes:** editorialScore=97/100, pairingScore=98.0/100 -> APPROVED (>=95).

## `rev-0042` — APPROVED -> MERGED AS `gmc-0038` (score: 98.0/100)

- **Truth 1:** Temperatures exceeding iron's Curie threshold destroy permanent ferromagnetism throughout deep planetary interiors.
- **Truth 2:** Convecting liquid alloy in the outer shell sustains a self-exciting geodynamo capable of reversing polarity.
- **Lie:** Earth's dipole magnetic field originates from a permanently magnetized solid crystal bar locked inside the inner core.
- **Explanation:** Core temperatures around 5,000–6,000 K far exceed iron's ~1,043 K Curie point, so permanent magnetization is impossible; Earth's field is actively generated by fluid dynamo convection in the liquid outer core.
- **Difficulty / Tags:** `hard` / `geomagnetism, geodynamo, earths-interior`
- **Author credit:** `corvus-globe-curator`
- **Sources:** https://www.usgs.gov/faqs/how-does-earths-core-generate-a-magnetic-field, https://en.wikipedia.org/wiki/Dynamo_theory
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `6.5` chars)
- **Content reflection:** PASS (meaningful=True, category=True, noNav=True, noTautology=True, noDangling=True)
- **Reviewer notes:** editorialScore=97/100, pairingScore=98.0/100 -> APPROVED (>=95).

## `rev-0043` — APPROVED -> MERGED AS `gmc-0099` (score: 98.0/100)

- **Truth 1:** Energetic protons and electrons spiral along geomagnetic field lines inside two toroidal trapping zones.
- **Truth 2:** Off-center dipole tilt dips ionizing particle flux lower over the South Atlantic Anomaly, raising satellite glitch risks.
- **Lie:** Van Allen radiation belts form a solid impenetrable plasma wall that vaporizes every spacecraft crossing low orbit.
- **Explanation:** The Van Allen belts consist of diffuse, magnetically trapped charged particles; fast-moving shielded spacecraft cross them safely with manageable cumulative radiation doses.
- **Difficulty / Tags:** `hard` / `magnetosphere, van-allen-belts, space-weather`
- **Author credit:** `corvus-globe-curator`
- **Sources:** https://science.nasa.gov/mission/van-allen-probes/, https://en.wikipedia.org/wiki/Van_Allen_radiation_belt
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `2.5` chars)
- **Content reflection:** PASS (meaningful=True, category=True, noNav=True, noTautology=True, noDangling=True)
- **Reviewer notes:** editorialScore=94/100, pairingScore=98.0/100 -> HOLD FOR REVIEW (<95). Hard=22/25 (-3: radiation-belt traversal is moderate difficulty), Truths=25/25, Lie=22/25 (-3: 'solid impenetrable plasma wall that vaporizes every spacecraft crossing low orbit' is overly hyperbolic rather than a subtle physics misconception), AntiSpoiler+Cite=25/25.

## `rev-0044` — APPROVED -> MERGED AS `gmc-0039` (score: 98.0/100)

- **Truth 1:** Transverse seismic shear waves propagate smoothly across 2,900 kilometers of solid silicate rock, ruling out global melting.
- **Truth 2:** Continental mountain roots sink deeper into ductile asthenosphere layers through Airy isostatic buoyancy equilibrium.
- **Lie:** Earth's rocky mantle forms an entirely molten liquid magma ocean supporting rigid tectonic plates afloat on top.
- **Explanation:** Because shear (S) seismic waves cannot traverse liquids yet pass cleanly through the mantle, geologists know the mantle is overwhelmingly solid rock that creeps plastically over millions of years.
- **Difficulty / Tags:** `hard` / `geophysics, plate-tectonics, seismology`
- **Author credit:** `corvus-globe-curator`
- **Sources:** https://www.usgs.gov/programs/earthquake-hazards/science/inside-earth, https://en.wikipedia.org/wiki/Mantle_(geology)
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `8.5` chars)
- **Content reflection:** PASS (meaningful=True, category=True, noNav=True, noTautology=True, noDangling=True)
- **Reviewer notes:** editorialScore=97/100, pairingScore=98.0/100 -> APPROVED (>=95).

## `rev-0045` — APPROVED -> MERGED AS `gmc-0040` (score: 98.0/100)

- **Truth 1:** Gas giants hold nearly 98 percent of planetary revolution budget through wide outer path radii.
- **Truth 2:** Protostellar magnetic braking transferred central rotational torque outward through early ionized accretion disks.
- **Lie:** Our Sun carries virtually all of the Solar System's combined orbital and axial angular momentum.
- **Explanation:** Although the Sun holds 99.86% of the Solar System's mass, it carries under 4% of the total angular momentum; Jupiter and the outer planets hold over 96% due to their huge orbital distances.
- **Difficulty / Tags:** `hard` / `angular-momentum, solar-system, astrophysics`
- **Author credit:** `corvus-globe-curator`
- **Sources:** https://en.wikipedia.org/wiki/Angular_momentum_problem, https://en.wikipedia.org/wiki/Solar_System
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `8.5` chars)
- **Content reflection:** PASS (meaningful=True, category=True, noNav=True, noTautology=True, noDangling=True)
- **Reviewer notes:** editorialScore=98/100, pairingScore=98.0/100 -> APPROVED (>=95).

## `rev-0046` — APPROVED -> MERGED AS `gmc-0041` (score: 96.4/100)

- **Truth 1:** JWST executes periodic halo trajectories around saddle-unstable L2 using small thruster corrections every few weeks.
- **Truth 2:** Trojan stability at equilateral L4 and L5 nodes requires a primary-to-secondary mass ratio exceeding 24.96.
- **Lie:** All five Lagrange points occur where two giant bodies exert equal opposite gravitational attraction with zero net acceleration.
- **Explanation:** In an inertial frame, a spacecraft at any Lagrange point accelerates centripetally around the barycenter; only in the co-rotating frame does centrifugal pseudoforce balance gravity, and L2 through L5 do not even lie between the two primaries.
- **Difficulty / Tags:** `hard` / `lagrange-points, orbital-mechanics, stability`
- **Author credit:** `corvus-globe-curator`
- **Sources:** https://science.nasa.gov/solar-system/resources/faq/what-are-lagrange-points/, https://en.wikipedia.org/wiki/Lagrange_point
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `15.5` chars)
- **Content reflection:** PASS (meaningful=True, category=True, noNav=True, noTautology=True, noDangling=True)
- **Reviewer notes:** editorialScore=98/100, pairingScore=96.4/100 -> APPROVED (>=95).

## `rev-0047` — APPROVED -> MERGED AS `gmc-0042` (score: 98.0/100)

- **Truth 1:** Io, Europa, and Ganymede lock into a stable 1:2:4 Laplace resonance that pumps continuous tidal volcanism.
- **Truth 2:** Jovian perturbations clear Kirkwood gaps across the main asteroid belt wherever period ratios destabilize eccentricity.
- **Lie:** Integer orbital resonances between moons or planets invariably trigger chaos and eject smaller bodies immediately.
- **Explanation:** While some mean-motion resonances like asteroid Kirkwood gaps destabilize orbits, others—such as the 1:2:4 Laplace resonance of Jupiter's Galilean moons or Neptune-Pluto's 3:2 lock—actively stabilize configurations.
- **Difficulty / Tags:** `hard` / `orbital-resonance, solar-system, tidal-heating`
- **Author credit:** `corvus-globe-curator`
- **Sources:** https://en.wikipedia.org/wiki/Orbital_resonance, https://en.wikipedia.org/wiki/Kirkwood_gap
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `1.5` chars)
- **Content reflection:** PASS (meaningful=True, category=True, noNav=True, noTautology=True, noDangling=True)
- **Reviewer notes:** editorialScore=98/100, pairingScore=98.0/100 -> APPROVED (>=95).

## `rev-0048` — APPROVED -> MERGED AS `gmc-0100` (score: 98.0/100)

- **Truth 1:** Weak equivalence requires inertial resistance to scale identically with gravitational coupling across all elemental compositions.
- **Truth 2:** Orbital MICROSCOPE experiments confirmed material-independent freefall to a precision of one part in 10^15.
- **Lie:** Dense lead spheres accelerate noticeably faster than aluminum spheres of matching radius even inside ultra-high vacuums.
- **Explanation:** By the weak equivalence principle, gravitational mass equals inertial mass for all materials, so in vacuum all objects fall with identical acceleration regardless of density or composition.
- **Difficulty / Tags:** `hard` / `equivalence-principle, gravity, general-relativity`
- **Author credit:** `corvus-globe-curator`
- **Sources:** https://en.wikipedia.org/wiki/Equivalence_principle, https://en.wikipedia.org/wiki/MICROSCOPE
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `2.0` chars)
- **Content reflection:** PASS (meaningful=True, category=True, noNav=True, noTautology=True, noDangling=True)
- **Reviewer notes:** editorialScore=94/100, pairingScore=98.0/100 -> HOLD FOR REVIEW (<95). Hard=19/25 (-6: heavier objects falling faster in vacuum is a classic introductory Galileo-era misconception despite MICROSCOPE truth), Truths=25/25, Lie=25/25, AntiSpoiler+Cite=25/25.

## `rev-0049` — APPROVED -> MERGED AS `gmc-0043` (score: 98.0/100)

- **Truth 1:** Laboratory torsion balances struggle with shielding weak forces, leaving big-G uncertain beyond roughly four significant figures.
- **Truth 2:** Planetary ephemerides constrain standard Keplerian products GM millions of times tighter than benchtop G alone.
- **Lie:** Newton's gravitational constant G is known to more decimal digits of precision than light speed or elementary charge.
- **Explanation:** Because gravity is far weaker than electromagnetism and cannot be shielded, G is the least precisely known fundamental constant in physics, with relative uncertainty around 22 parts per million.
- **Difficulty / Tags:** `hard` / `gravitational-constant, metrology, gravity`
- **Author credit:** `corvus-globe-curator`
- **Sources:** https://physics.nist.gov/cgi-bin/cuu/Value?bg, https://en.wikipedia.org/wiki/Gravitational_constant
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `3.0` chars)
- **Content reflection:** PASS (meaningful=True, category=True, noNav=True, noTautology=True, noDangling=True)
- **Reviewer notes:** editorialScore=98/100, pairingScore=98.0/100 -> APPROVED (>=95).

## `rev-0050` — APPROVED -> MERGED AS `gmc-0044` (score: 98.0/100)

- **Truth 1:** Medium-Earth altitude weakens spacetime curvature, accelerating onboard cesium ticks by forty-five microseconds daily.
- **Truth 2:** Uncorrected timing offsets would accumulate roughly eleven kilometers of horizontal positioning drift every twenty-four hours.
- **Lie:** GPS atomic clocks skip relativistic adjustments because orbital velocity dilation cancels height blueshift completely.
- **Explanation:** GPS satellite speed slows onboard clocks by ~7 microseconds per day while weaker gravity at 20,200 km altitude speeds them up by ~45 microseconds per day, leaving a net +38 microsecond daily offset that must be corrected.
- **Difficulty / Tags:** `hard` / `gps, general-relativity, time-dilation`
- **Author credit:** `corvus-globe-curator`
- **Sources:** https://en.wikipedia.org/wiki/Error_analysis_for_the_Global_Positioning_System, https://www.gps.gov/systems/gps/space/
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `4.0` chars)
- **Content reflection:** PASS (meaningful=True, category=True, noNav=True, noTautology=True, noDangling=True)
- **Reviewer notes:** editorialScore=98/100, pairingScore=98.0/100 -> APPROVED (>=95).

## `rev-0051` — APPROVED -> MERGED AS `gmc-0045` (score: 98.0/100)

- **Truth 1:** Friedmann equations link cosmic expansion rates directly to total energy density and spatial curvature.
- **Truth 2:** Homogeneous isotropic cosmological models feature zero preferred center across expanding comoving grids.
- **Lie:** The Big Bang started as an ordinary point explosion erupting inside pre-existing empty outer space.
- **Explanation:** Big Bang cosmology describes metric expansion of spacetime itself everywhere simultaneously rather than debris blasting outward from a central point into empty void.
- **Difficulty / Tags:** `hard` / `cosmology, big-bang, flrw-metric`
- **Author credit:** `corvus-globe-curator`
- **Sources:** https://science.nasa.gov/universe/overview/, https://map.gsfc.nasa.gov/universe/bb_concepts.html
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `4.5` chars)
- **Content reflection:** PASS (meaningful=True, category=True, noNav=True, noTautology=True, noDangling=True)
- **Reviewer notes:** editorialScore=98/100, pairingScore=98.0/100 -> APPROVED (>=95). Big Bang metric expansion vs explosion-into-empty-space misconception.

## `rev-0052` — APPROVED -> MERGED AS `gmc-0046` (score: 98.0/100)

- **Truth 1:** Spacetime metric stretching separates distant quasars faster than vacuum c beyond the Hubble sphere.
- **Truth 2:** Cosmological particle horizons mark the farthest causal signals able to reach observers since time zero.
- **Lie:** Special relativity forbids remote galaxies from ever exhibiting recession speeds exceeding light velocity.
- **Explanation:** Special relativity bounds local peculiar velocities through spacetime, whereas general relativity permits metric expansion to separate distant comoving galaxies faster than c.
- **Difficulty / Tags:** `hard` / `cosmology, hubble-radius, relativity`
- **Author credit:** `corvus-globe-curator`
- **Sources:** https://www.mso.anu.edu.au/~charley/papers/LineweaverDavisSciAm.pdf, https://en.wikipedia.org/wiki/Metric_expansion_of_space
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `4.0` chars)
- **Content reflection:** PASS (meaningful=True, category=True, noNav=True, noTautology=True, noDangling=True)
- **Reviewer notes:** editorialScore=99/100, pairingScore=98.0/100 -> APPROVED (>=95). Superluminal recession beyond Hubble sphere vs SR local speed limit.

## `rev-0053` — APPROVED -> MERGED AS `gmc-0047` (score: 98.0/100)

- **Truth 1:** Tolman surface brightness dims remote galaxies steeply across four powers of one plus z.
- **Truth 2:** Expanding metric scale factors stretch traveling photon wavelengths continuously across cosmic history.
- **Lie:** Cosmological redshift acts like classical Doppler shifts from projectiles racing through static space.
- **Explanation:** Cosmological redshift accumulates from spacetime scale-factor growth while photons are in transit rather than a single velocity impulse at emission inside static space.
- **Difficulty / Tags:** `hard` / `cosmology, redshift, scale-factor`
- **Author credit:** `corvus-globe-curator`
- **Sources:** https://ned.ipac.caltech.edu/level5/Glossary/Essay_redshift.html, https://en.wikipedia.org/wiki/Redshift
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `6.5` chars)
- **Content reflection:** PASS (meaningful=True, category=True, noNav=True, noTautology=True, noDangling=True)
- **Reviewer notes:** editorialScore=99/100, pairingScore=98.0/100 -> APPROVED (>=95). Cosmological scale-factor redshift & Tolman dimming vs static Doppler myth.

## `rev-0054` — APPROVED -> MERGED AS `gmc-0048` (score: 97.8/100)

- **Truth 1:** Hydrogen recombination at 3000 K let early thermal light stream freely across transparent cosmos.
- **Truth 2:** COBE FIRAS measurements match an ideal blackbody spectrum at 2.725 kelvin.
- **Lie:** Cosmic microwave background radiation originated from nuclear burning inside Population III stars.
- **Explanation:** The CMB is relic thermal radiation released at recombination roughly 380,000 years after the Big Bang, long before the first stars ignited.
- **Difficulty / Tags:** `hard` / `cosmology, cmb, recombination`
- **Author credit:** `corvus-globe-curator`
- **Sources:** https://www.esa.int/Science_Exploration/Space_Science/Planck/Planck_and_the_cosmic_microwave_background, https://lambda.gsfc.nasa.gov/education/graphic_history/microwaves.html
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `12.5` chars)
- **Content reflection:** PASS (meaningful=True, category=True, noNav=True, noTautology=True, noDangling=True)
- **Reviewer notes:** editorialScore=98/100, pairingScore=97.8/100 -> APPROVED (>=95). CMB recombination blackbody origin vs Population III starlight myth.

## `rev-0055` — APPROVED -> MERGED AS `gmc-0049` (score: 98.0/100)

- **Truth 1:** Coupled baryon-photon plasma oscillated acoustically inside primordial potential wells prior to decoupling.
- **Truth 2:** Large-angle temperature ripples trace Sachs-Wolfe gravitational redshifts imprinted across last scattering.
- **Lie:** Harmonic peaks in microwave background power spectra record ancient supernova blast waves from early galaxy collisions.
- **Explanation:** The CMB acoustic peaks come from standing compression waves in the pre-recombination baryon-photon fluid rather than stellar explosions or galaxy mergers.
- **Difficulty / Tags:** `hard` / `cosmology, cmb, acoustic-peaks`
- **Author credit:** `corvus-globe-curator`
- **Sources:** https://background.uchicago.edu/~whu/intermediate/acoustic.html, https://map.gsfc.nasa.gov/universe/bb_tests_cmb.html
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `12.0` chars)
- **Content reflection:** PASS (meaningful=True, category=True, noNav=True, noTautology=True, noDangling=True)
- **Reviewer notes:** editorialScore=99/100, pairingScore=98.0/100 -> APPROVED (>=95). CMB acoustic peaks & Sachs-Wolfe effect vs supernova blast waves myth.

## `rev-0056` — APPROVED -> MERGED AS `gmc-0050` (score: 98.0/100)

- **Truth 1:** Unstable five-nucleon and eight-nucleon isotopes blocked primordial fusion chains past lithium.
- **Truth 2:** Deuterium abundance ratios tightly constrain cosmic baryon density during early thermal cooling.
- **Lie:** Big Bang nucleosynthesis forged heavy elements up through iron and uranium within three minutes.
- **Explanation:** Primordial nucleosynthesis halted around helium and trace lithium because rapid expansion cooled the plasma and no stable nuclei exist at mass numbers 5 or 8.
- **Difficulty / Tags:** `hard` / `cosmology, nucleosynthesis, big-bang`
- **Author credit:** `corvus-globe-curator`
- **Sources:** https://map.gsfc.nasa.gov/universe/bb_tests_ele.html, https://pdg.lbl.gov/2024/reviews/rpp2024-rev-bbang-nucleosynthesis.pdf
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `0.5` chars)
- **Content reflection:** PASS (meaningful=True, category=True, noNav=True, noTautology=True, noDangling=True)
- **Reviewer notes:** editorialScore=98/100, pairingScore=98.0/100 -> APPROVED (>=95). BBN light-element ceiling vs forging iron/uranium in 3 minutes myth.

## `rev-0057` — APPROVED -> MERGED AS `gmc-0051` (score: 98.0/100)

- **Truth 1:** Electron-positron annihilation heated primordial photons to roughly 1.4 times the cold relic lepton temperature.
- **Truth 2:** Weak nuclear reactions froze out near 1 MeV when expansion outpaced collision rates in early plasma.
- **Lie:** Cosmic neutrinos decoupled from hot radiation simultaneously alongside microwave background light.
- **Explanation:** Weakly interacting neutrinos decoupled about one second after the Big Bang at ~1 MeV, whereas photons remained coupled to electrons until recombination ~380,000 years later.
- **Difficulty / Tags:** `hard` / `cosmology, neutrinos, early-universe`
- **Author credit:** `corvus-globe-curator`
- **Sources:** https://en.wikipedia.org/wiki/Cosmic_neutrino_background, https://pdg.lbl.gov/2024/reviews/rpp2024-rev-neutrinos-in-cosmology.pdf
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `8.0` chars)
- **Content reflection:** PASS (meaningful=True, category=True, noNav=True, noTautology=True, noDangling=True)
- **Reviewer notes:** editorialScore=99/100, pairingScore=98.0/100 -> APPROVED (>=95). CNB ~1s freeze-out and (4/11)^(1/3) temperature vs simultaneous decoupling with CMB.

## `rev-0058` — APPROVED -> MERGED AS `gmc-0052` (score: 98.0/100)

- **Truth 1:** Exponential early stretching drives spatial curvature toward zero while unifying causally disconnected patches.
- **Truth 2:** Microscopic vacuum fluctuations expanded into macroscopic density seeds for later galaxy clustering.
- **Lie:** Cosmic inflation describes today's late-time acceleration driven by a persistent cosmological constant.
- **Explanation:** Cosmic inflation occurred within the first fraction of a second via a high-energy scalar inflaton field, distinct from today's low-energy dark-energy acceleration.
- **Difficulty / Tags:** `hard` / `cosmology, inflation, early-universe`
- **Author credit:** `corvus-globe-curator`
- **Sources:** https://map.gsfc.nasa.gov/universe/bb_cosmo_infl.html, https://www.nobelprize.org/prizes/physics/2019/peebles/facts/
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `2.5` chars)
- **Content reflection:** PASS (meaningful=True, category=True, noNav=True, noTautology=True, noDangling=True)
- **Reviewer notes:** editorialScore=98/100, pairingScore=98.0/100 -> APPROVED (>=95). Primordial inflation (horizon/flatness/seeds) vs present-day dark energy.

## `rev-0059` — APPROVED -> MERGED AS `gmc-0053` (score: 98.0/100)

- **Truth 1:** Measured acoustic peak angles match Euclidean triangles across vast extragalactic baselines within tiny margins.
- **Truth 2:** Critical density equals 3H^2 divided by 8 pi times Newton's gravitational constant.
- **Lie:** Cosmological flatness measurements imply that three-dimensional space forms a razor-thin planar sheet.
- **Explanation:** A spatially flat FLRW universe is fully three-dimensional with zero Gaussian spatial curvature, meaning parallel light rays maintain constant separation globally.
- **Difficulty / Tags:** `hard` / `cosmology, curvature, flatness`
- **Author credit:** `corvus-globe-curator`
- **Sources:** https://map.gsfc.nasa.gov/universe/uni_shape.html, https://en.wikipedia.org/wiki/Shape_of_the_universe
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `4.5` chars)
- **Content reflection:** PASS (meaningful=True, category=True, noNav=True, noTautology=True, noDangling=True)
- **Reviewer notes:** editorialScore=98/100, pairingScore=98.0/100 -> APPROVED (>=95). 3D zero spatial curvature vs 2D thin-sheet misconception.

## `rev-0060` — APPROVED -> MERGED AS `gmc-0054` (score: 98.0/100)

- **Truth 1:** Comoving distances to the farthest visible horizon exceed forty-six Gly today.
- **Truth 2:** Photons emitted at recombination traveled through stretching metric space across eons.
- **Lie:** Because cosmic age equals 13.8 billion years, the observable edge sits at that exact radius.
- **Explanation:** While photons traveled toward us for 13.8 billion years, cosmic expansion carried their emitting regions outward to a current proper radius near 46.5 billion light-years.
- **Difficulty / Tags:** `hard` / `cosmology, horizon, comoving-distance`
- **Author credit:** `corvus-globe-curator`
- **Sources:** https://science.nasa.gov/universe/overview/, https://en.wikipedia.org/wiki/Observable_universe
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `10.0` chars)
- **Content reflection:** PASS (meaningful=True, category=True, noNav=True, noTautology=True, noDangling=True)
- **Reviewer notes:** editorialScore=99/100, pairingScore=98.0/100 -> APPROVED (>=95). Observable universe ~46.5 Gly radius vs 13.8 Gly naive age-times-c myth.

## `rev-0061` — APPROVED -> MERGED AS `gmc-0055` (score: 98.0/100)

- **Truth 1:** Virialized galaxy clusters decouple cleanly from background metric drift under mutual self-gravity.
- **Truth 2:** Electrostatic Coulomb attraction locks Bohr orbital radii rigidly against cosmological stretching.
- **Lie:** Hubble expansion steadily inflates atomic diameters, planetary orbits, and spiral galaxies alike.
- **Explanation:** Bound systems held together by electromagnetism or local gravity have collapsed out of the cosmic Hubble flow and do not expand as the universe grows.
- **Difficulty / Tags:** `hard` / `cosmology, hubble-law, gravity`
- **Author credit:** `corvus-globe-curator`
- **Sources:** https://ned.ipac.caltech.edu/level5/Sept01/Misconceptions/Misconceptions_5.html, https://en.wikipedia.org/wiki/Expansion_of_the_universe
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `1.5` chars)
- **Content reflection:** PASS (meaningful=True, category=True, noNav=True, noTautology=True, noDangling=True)
- **Reviewer notes:** editorialScore=97/100, pairingScore=98.0/100 -> APPROVED (>=95). Bound systems decouple from Hubble flow vs atoms/orbits expanding myth.

## `rev-0062` — APPROVED -> MERGED AS `gmc-0056` (score: 98.0/100)

- **Truth 1:** Finite cosmic lookback time limits the observable stellar volume contributing visible optical flux.
- **Truth 2:** Wavelength stretching dims ancient ultraviolet radiation into infrared bands carrying lower photon energy.
- **Lie:** Night skies look dark mainly because thick interstellar soot absorbs starlight across an infinite cosmos.
- **Explanation:** In an infinitely old static universe, dust would quickly heat to stellar temperatures and glow brightly; finite cosmic age and redshift resolve Olbers' paradox.
- **Difficulty / Tags:** `hard` / `cosmology, olbers-paradox, redshift`
- **Author credit:** `corvus-globe-curator`
- **Sources:** https://math.ucr.edu/home/baez/physics/Relativity/GR/olbers.html, https://en.wikipedia.org/wiki/Olbers%27_paradox
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `2.5` chars)
- **Content reflection:** PASS (meaningful=True, category=True, noNav=True, noTautology=True, noDangling=True)
- **Reviewer notes:** editorialScore=97/100, pairingScore=98.0/100 -> APPROVED (>=95). Olbers' paradox resolution (finite age + redshift) vs opaque dust myth.

## `rev-0063` — APPROVED -> MERGED AS `gmc-0057` (score: 98.0/100)

- **Truth 1:** Weak lensing surveys of colliding Bullet Cluster galaxies separate unseen mass from hot X-ray gas.
- **Truth 2:** Third-to-second acoustic peak ratios in microwave maps require abundant non-baryonic potential wells.
- **Lie:** Astronomers proposed dark matter solely to patch flat spiral rotation curves with no independent corroboration.
- **Explanation:** Beyond galactic rotation curves, dark matter is independently confirmed by galaxy cluster lensing offsets, CMB peak heights, and large-scale filament growth.
- **Difficulty / Tags:** `hard` / `cosmology, dark-matter, bullet-cluster`
- **Author credit:** `corvus-globe-curator`
- **Sources:** https://chandra.harvard.edu/photo/2006/1e0657/, https://en.wikipedia.org/wiki/Bullet_Cluster
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `11.5` chars)
- **Content reflection:** PASS (meaningful=True, category=True, noNav=True, noTautology=True, noDangling=True)
- **Reviewer notes:** editorialScore=98/100, pairingScore=98.0/100 -> APPROVED (>=95). Multi-probe dark matter evidence vs rotation-curves-only myth.

## `rev-0064` — APPROVED -> MERGED AS `gmc-0058` (score: 98.0/100)

- **Truth 1:** Lyman-alpha forest absorption spectra rule out relativistic neutrinos as the dominant cosmic constituent.
- **Truth 2:** Collisionless cold particles cluster hierarchically from small clumps upward into giant filaments.
- **Lie:** Non-baryonic dark matter halos radiate and absorb faint infrared photons much like frigid molecular clouds.
- **Explanation:** Cold dark matter is electromagnetically neutral and neither absorbs, reflects, nor emits photons across any band, interacting primarily via gravity.
- **Difficulty / Tags:** `hard` / `cosmology, dark-matter, structure-formation`
- **Author credit:** `corvus-globe-curator`
- **Sources:** https://home.cern/science/physics/dark-matter, https://en.wikipedia.org/wiki/Cold_dark_matter
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `5.5` chars)
- **Content reflection:** PASS (meaningful=True, category=True, noNav=True, noTautology=True, noDangling=True)
- **Reviewer notes:** editorialScore=98/100, pairingScore=98.0/100 -> APPROVED (>=95). Collisionless EM-transparent CDM vs faint IR emission/absorption myth.

## `rev-0065` — APPROVED -> MERGED AS `gmc-0059` (score: 98.0/100)

- **Truth 1:** Baryons and cold dark matter dominated early dynamics for over seven Gyr, braking outward recession.
- **Truth 2:** Vacuum energy maintains negative isotropic pressure proportional to minus one times energy density.
- **Lie:** Accelerating cosmic growth started immediately after nucleosynthesis and persisted unbroken throughout history.
- **Explanation:** Cosmic expansion decelerated under matter gravity for billions of years before dark energy took over around redshift z ≈ 0.6 and triggered late-time acceleration.
- **Difficulty / Tags:** `hard` / `cosmology, dark-energy, acceleration`
- **Author credit:** `corvus-globe-curator`
- **Sources:** https://www.nobelprize.org/prizes/physics/2011/summary/, https://science.nasa.gov/astrophysics/focus-areas/what-is-dark-energy/
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `11.5` chars)
- **Content reflection:** PASS (meaningful=True, category=True, noNav=True, noTautology=True, noDangling=True)
- **Reviewer notes:** editorialScore=98/100, pairingScore=98.0/100 -> APPROVED (>=95). Deceleration-to-acceleration transition vs continuous acceleration since Big Bang.

## `rev-0066` — APPROVED -> MERGED AS `gmc-0060` (score: 98.0/100)

- **Truth 1:** Phillips luminosity correlations calibrate peak absolute magnitude using light-curve decline rates over fifteen days.
- **Truth 2:** Thermonuclear runaway ignites carbon-oxygen white dwarfs approaching the relativistic Chandrasekhar threshold.
- **Lie:** Type Ia supernovae act as standard candles because massive red supergiants always collapse at identical brightness.
- **Explanation:** Type Ia explosions come from white dwarfs near the Chandrasekhar limit rather than massive supergiants, and they are standardizable only after decline-rate calibration.
- **Difficulty / Tags:** `hard` / `cosmology, supernovae, distance-ladder`
- **Author credit:** `corvus-globe-curator`
- **Sources:** https://www.nobelprize.org/prizes/physics/2011/press-release/, https://en.wikipedia.org/wiki/Type_Ia_supernova
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `1.5` chars)
- **Content reflection:** PASS (meaningful=True, category=True, noNav=True, noTautology=True, noDangling=True)
- **Reviewer notes:** editorialScore=98/100, pairingScore=98.0/100 -> APPROVED (>=95). Type Ia white dwarf Phillips calibration vs identical supergiant collapse myth.

## `rev-0067` — APPROVED -> MERGED AS `gmc-0061` (score: 98.0/100)

- **Truth 1:** Galaxy clustering surveys detect a preferred correlation bump near 150 megaparsecs across cosmic scales.
- **Truth 2:** Sound oscillations froze at recombination when photon decoupling silenced ionized plasma.
- **Lie:** Baryon acoustic waves track active pressure ripples still racing rapidly across empty intergalactic voids.
- **Explanation:** Once photons decoupled at recombination, the sound speed plummeted and the primordial acoustic density shell froze as a static comoving ~150 Mpc ruler.
- **Difficulty / Tags:** `hard` / `cosmology, bao, standard-ruler`
- **Author credit:** `corvus-globe-curator`
- **Sources:** https://en.wikipedia.org/wiki/Baryon_acoustic_oscillations, https://www.desi.lbl.gov/
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `9.5` chars)
- **Content reflection:** PASS (meaningful=True, category=True, noNav=True, noTautology=True, noDangling=True)
- **Reviewer notes:** editorialScore=98/100, pairingScore=98.0/100 -> APPROVED (>=95). Frozen ~150 Mpc BAO ruler vs currently propagating sound waves myth.

## `rev-0068` — APPROVED -> MERGED AS `gmc-0062` (score: 98.0/100)

- **Truth 1:** Early CMB modeling favors sixty-seven kilometers per second per megaparsec while Cepheid ladders yield seventy-three.
- **Truth 2:** Gravitational-wave binary inspirals offer independent standard-siren distance calibrations free of dust extinction.
- **Lie:** The Hubble tension means cosmologists cannot constrain cosmic expansion rates better than a factor of ten.
- **Explanation:** The Hubble tension is an ~8–9% discrepancy between ~67 and ~73 km/s/Mpc, far narrower than an order-of-magnitude uncertainty in cosmic age or expansion.
- **Difficulty / Tags:** `hard` / `cosmology, hubble-tension, standard-sirens`
- **Author credit:** `corvus-globe-curator`
- **Sources:** https://science.nasa.gov/missions/hubble/hubble-finds-universe-expanding-faster-than-expected/, https://en.wikipedia.org/wiki/Hubble%27s_law#Hubble_tension
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `10.0` chars)
- **Content reflection:** PASS (meaningful=True, category=True, noNav=True, noTautology=True, noDangling=True)
- **Reviewer notes:** editorialScore=97/100, pairingScore=98.0/100 -> APPROVED (>=95). Hubble tension (~67 vs ~73 km/s/Mpc) vs factor-of-ten uncertainty myth.

## `rev-0069` — APPROVED -> MERGED AS `gmc-0063` (score: 98.0/100)

- **Truth 1:** Henrietta Swan Leavitt established a tight logarithmic link between pulsation period and intrinsic luminosity.
- **Truth 2:** Doubly ionized helium traps outgoing stellar heat through opacity changes driving radial kappa-mechanism cycles.
- **Lie:** Cepheid variables anchor galactic distance ladders because every pulsating giant shines with equal peak brightness.
- **Explanation:** Cepheids vary widely in intrinsic luminosity depending on mass and pulsation period; astronomers calibrate their brightness via Leavitt's period-luminosity law.
- **Difficulty / Tags:** `hard` / `distance-ladder, cepheids, astrophysics`
- **Author credit:** `corvus-globe-curator`
- **Sources:** https://science.nasa.gov/missions/hubble/nasas-hubble-celebrates-centennial-of-leavitts-cosmic-yardstick/, https://en.wikipedia.org/wiki/Cepheid_variable
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `4.0` chars)
- **Content reflection:** PASS (meaningful=True, category=True, noNav=True, noTautology=True, noDangling=True)
- **Reviewer notes:** editorialScore=98/100, pairingScore=98.0/100 -> APPROVED (>=95). Leavitt period-luminosity + kappa mechanism vs equal peak luminosity myth.

## `rev-0070` — APPROVED -> MERGED AS `gmc-0064` (score: 98.0/100)

- **Truth 1:** Tully-Fisher scaling connects spiral rotation velocities tightly with total intrinsic optical output.
- **Truth 2:** Tip-of-the-red-giant-branch stars flash helium cores at consistent bolometric thresholds across old populations.
- **Lie:** Extragalactic distance measurements rely exclusively on cosmological spectra without empirical galaxy calibrations.
- **Explanation:** Independent geometric and stellar calibrators—including Cepheids, TRGB stars, Tully-Fisher, and surface brightness fluctuations—anchor the cosmic distance ladder.
- **Difficulty / Tags:** `hard` / `distance-ladder, tully-fisher, trgb`
- **Author credit:** `corvus-globe-curator`
- **Sources:** https://www.astro.ucla.edu/~wright/distance.htm, https://en.wikipedia.org/wiki/Cosmic_distance_ladder
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `8.5` chars)
- **Content reflection:** PASS (meaningful=True, category=True, noNav=True, noTautology=True, noDangling=True)
- **Reviewer notes:** editorialScore=98/100, pairingScore=98.0/100 -> APPROVED (>=95). Empirical extragalactic rungs (Tully-Fisher, TRGB) vs redshift-only myth.

## `rev-0071` — APPROVED -> MERGED AS `gmc-0065` (score: 98.0/100)

- **Truth 1:** Time-component metric distortions dominate weak-field Newtonian acceleration for slowly moving test masses.
- **Truth 2:** Unpowered orbiting satellites trace extremal geodesics across curved 4D spacetime manifolds.
- **Lie:** General relativity models gravity exclusively by stretching flat three-dimensional space like rubber sheets.
- **Explanation:** Relativistic gravity curves four-dimensional spacetime, and for slow-moving objects like planets and falling apples, curvature in the time metric component dominates.
- **Difficulty / Tags:** `hard` / `relativity, spacetime, geodesics`
- **Author credit:** `corvus-globe-curator`
- **Sources:** https://einstein.stanford.edu/SPACETIME/spacetime2.html, https://en.wikipedia.org/wiki/General_relativity
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `8.5` chars)
- **Content reflection:** PASS (meaningful=True, category=True, noNav=True, noTautology=True, noDangling=True)
- **Reviewer notes:** editorialScore=98/100, pairingScore=98.0/100 -> APPROVED (>=95). 4D spacetime & g_00 time curvature vs flat-3D rubber-sheet-only myth.

## `rev-0072` — APPROVED -> MERGED AS `gmc-0066` (score: 98.0/100)

- **Truth 1:** Einstein rings form when background quasars align closely behind foreground galaxy wells along null paths.
- **Truth 2:** Shapiro time delay slows radar echoes grazing solar limb potential basins by measurable microseconds.
- **Lie:** Gravitational lensing deflects distant starlight only when photons scatter off dense stellar corona plasma.
- **Explanation:** Gravitational lensing bends light rays in pure vacuum because spacetime curvature alters null geodesics independently of photon frequency or plasma refraction.
- **Difficulty / Tags:** `hard` / `relativity, gravitational-lensing, shapiro-delay`
- **Author credit:** `corvus-globe-curator`
- **Sources:** https://science.nasa.gov/mission/hubble/science/science-behind-the-discoveries/gravitational-lenses/, https://en.wikipedia.org/wiki/Gravitational_lens
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `3.5` chars)
- **Content reflection:** PASS (meaningful=True, category=True, noNav=True, noTautology=True, noDangling=True)
- **Reviewer notes:** editorialScore=98/100, pairingScore=98.0/100 -> APPROVED (>=95). Achromatic vacuum geodesic lensing & Shapiro delay vs plasma scattering myth.

## `rev-0073` — APPROVED -> MERGED AS `gmc-0067` (score: 98.0/100)

- **Truth 1:** Quadrupole binary inspirals emit transverse-traceless strain ripples propagating at vacuum light speed.
- **Truth 2:** Chirp mass parameters govern rising frequency sweeps captured across kilometer-scale laser interferometers.
- **Lie:** Gravitational waves need electromagnetic fields as a carrier medium and stall inside opaque dust clouds.
- **Explanation:** Gravitational radiation is a propagating ripple of spacetime curvature itself that passes virtually unimpeded through opaque gas, dust, and stars at speed c.
- **Difficulty / Tags:** `hard` / `relativity, gravitational-waves, ligo`
- **Author credit:** `corvus-globe-curator`
- **Sources:** https://www.ligo.caltech.edu/page/what-are-gw, https://en.wikipedia.org/wiki/Gravitational_wave
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `1.0` chars)
- **Content reflection:** PASS (meaningful=True, category=True, noNav=True, noTautology=True, noDangling=True)
- **Reviewer notes:** editorialScore=98/100, pairingScore=98.0/100 -> APPROVED (>=95). Quadrupole strain ripples & chirp mass vs EM medium / opaque blocking myth.

## `rev-0074` — APPROVED -> MERGED AS `gmc-0068` (score: 98.0/100)

- **Truth 1:** Gravity Probe B gyroscopes measured tiny Lense-Thirring spin precessions matching relativistic gravitomagnetic forecasts.
- **Truth 2:** Orbital geodetic drift tilts spinning axes gradually as satellites sweep through curved static potentials.
- **Lie:** Rotating planets drag surrounding spacetime solely along dipolar magnetic lines rather than mass currents.
- **Explanation:** Frame-dragging is a purely gravitational effect generated by rotating mass-energy currents and persists even for completely unmagnetized spinning bodies.
- **Difficulty / Tags:** `hard` / `relativity, frame-dragging, gravitomagnetism`
- **Author credit:** `corvus-globe-curator`
- **Sources:** https://einstein.stanford.edu/, https://en.wikipedia.org/wiki/Frame-dragging
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `7.5` chars)
- **Content reflection:** PASS (meaningful=True, category=True, noNav=True, noTautology=True, noDangling=True)
- **Reviewer notes:** editorialScore=99/100, pairingScore=98.0/100 -> APPROVED (>=95). Lense-Thirring mass-current frame-dragging vs magnetic-field myth.

## `rev-0075` — APPROVED -> MERGED AS `gmc-0069` (score: 98.0/100)

- **Truth 1:** Pound-Rebka tower trials verified tiny gamma-ray frequency shifts across 22.5 vertical meters.
- **Truth 2:** Clocks deeper inside static wells tick slower despite vanishing net forces at symmetric centers.
- **Lie:** Gravitational time dilation scales with local surface acceleration rather than potential depth.
- **Explanation:** Time dilation depends on gravitational potential difference, not local g; at Earth's center g vanishes by symmetry, yet clocks tick slower than at the surface.
- **Difficulty / Tags:** `hard` / `relativity, time-dilation, pound-rebka`
- **Author credit:** `corvus-globe-curator`
- **Sources:** https://math.ucr.edu/home/baez/physics/Relativity/GR/hafele.html, https://en.wikipedia.org/wiki/Gravitational_time_dilation
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `0.0` chars)
- **Content reflection:** PASS (meaningful=True, category=True, noNav=True, noTautology=True, noDangling=True)
- **Reviewer notes:** editorialScore=98/100, pairingScore=98.0/100 -> APPROVED (>=95). Potential depth Phi vs local acceleration g myth.

## `rev-0076` — APPROVED -> MERGED AS `gmc-0070` (score: 98.0/100)

- **Truth 1:** Relativistic inverse-cube terms advance innermost perihelion orientation by 43" per century.
- **Truth 2:** Newtonian tugs from sibling worlds supply roughly 532 arcseconds of secular apsidal drift.
- **Lie:** Mercury's total orbital precession arises solely from curved spacetime without planetary perturbations.
- **Explanation:** Of Mercury's ~575 arcseconds per century of total observed perihelion advance, Newtonian planetary perturbations account for ~532 arcseconds, while general relativity explains the remaining ~43-arcsecond anomalous residual.
- **Difficulty / Tags:** `hard` / `relativity, mercury, precession`
- **Author credit:** `corvus-globe-curator`
- **Sources:** https://einstein.stanford.edu/content/relativity/a11278.html, https://en.wikipedia.org/wiki/Tests_of_general_relativity#Perihelion_precession_of_Mercury
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `12.0` chars)
- **Content reflection:** PASS (meaningful=True, category=True, noNav=True, noTautology=True, noDangling=True)
- **Reviewer notes:** editorialScore=98/100, pairingScore=98.0/100 -> APPROVED (>=95). ~575"/cy total = 532"/cy planetary tugs + 43"/cy GR anomalous residual vs 100% GR myth.

## `rev-0077` — APPROVED -> MERGED AS `gmc-0071` (score: 98.0/100)

- **Truth 1:** Semiclassical thermal emission scales inversely with total singularity mass in curved quantum field theory.
- **Truth 2:** Virtual pair fluctuations near event horizons yield faint outgoing blackbody particle spectra.
- **Lie:** Hawking radiation escapes black holes by splitting real atoms inside cores through superluminal tunnels.
- **Explanation:** Hawking radiation originates from quantum field vacuum effects just outside the event horizon, without anything crossing outward from inside the singularity.
- **Difficulty / Tags:** `hard` / `relativity, black-holes, hawking-radiation`
- **Author credit:** `corvus-globe-curator`
- **Sources:** https://www.cam.ac.uk/stories/stephen-hawking-hawking-radiation, https://en.wikipedia.org/wiki/Hawking_radiation
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `3.5` chars)
- **Content reflection:** PASS (meaningful=True, category=True, noNav=True, noTautology=True, noDangling=True)
- **Reviewer notes:** editorialScore=97/100, pairingScore=98.0/100 -> APPROVED (>=95). Horizon vacuum quantum effect & T~1/M vs superluminal interior tunnels.

## `rev-0078` — APPROVED -> MERGED AS `gmc-0072` (score: 98.0/100)

- **Truth 1:** Very-long-baseline radio arrays synthesize planetary apertures resolving glowing plasma rings around supermassive centers.
- **Truth 2:** Unstable circular photon spheres outline dark central shadow boundaries roughly 2.6 Schwarzschild radii wide.
- **Lie:** Horizon telescopes capture sharp portraits by directly photographing optical light emitted from inside black holes.
- **Explanation:** No radiation escapes from inside an event horizon; EHT maps millimeter radio emission from hot magnetized plasma orbiting just outside the photon capture zone.
- **Difficulty / Tags:** `hard` / `relativity, black-holes, eht`
- **Author credit:** `corvus-globe-curator`
- **Sources:** https://eventhorizontelescope.org/science, https://science.nasa.gov/universe/black-holes/
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `0.5` chars)
- **Content reflection:** PASS (meaningful=True, category=True, noNav=True, noTautology=True, noDangling=True)
- **Reviewer notes:** editorialScore=97/100, pairingScore=98.0/100 -> APPROVED (>=95). EHT VLBI photon sphere shadow vs light from inside event horizon myth.

## `rev-0079` — APPROVED -> MERGED AS `gmc-0073` (score: 98.0/100)

- **Truth 1:** Radiative random-walk scattering delays central thermal diffusion roughly 100,000 years inside dense stars.
- **Truth 2:** Turbulent overturning convection plumes transport heat swiftly across the outer 30% of photospheric radius.
- **Lie:** Gamma photons generated inside the solar core shoot straight out to the surface in two seconds.
- **Explanation:** Dense ionized plasma repeatedly absorbs and re-emits core photons on sub-centimeter mean free paths, turning a 2.3-second straight trip into a ~10^5-year random walk.
- **Difficulty / Tags:** `hard` / `astrophysics, sun, radiative-transfer`
- **Author credit:** `corvus-globe-curator`
- **Sources:** https://solarscience.msfc.nasa.gov/interior.shtml, https://en.wikipedia.org/wiki/Radiative_zone
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `12.0` chars)
- **Content reflection:** PASS (meaningful=True, category=True, noNav=True, noTautology=True, noDangling=True)
- **Reviewer notes:** editorialScore=97/100, pairingScore=98.0/100 -> APPROVED (>=95). Solar radiative random walk (~10^5 yr) + convective zone vs 2-second direct escape.

## `rev-0080` — APPROVED -> MERGED AS `gmc-0074` (score: 98.0/100)

- **Truth 1:** Weakly interacting fusion particles escape stellar interiors unimpeded to reach terrestrial tanks in 8.3 minutes.
- **Truth 2:** Mikheyev-Smirnov-Wolfenstein matter oscillations transform electron flavors, solving historic detection deficits.
- **Lie:** Solar neutrinos linger inside dense plasma for a hundred millennia alongside scattered electromagnetic radiation.
- **Explanation:** Because neutrinos interact only via the weak force, they pass straight out of the solar core at nearly light speed in seconds rather than scattering like photons.
- **Difficulty / Tags:** `hard` / `astrophysics, neutrinos, sun`
- **Author credit:** `corvus-globe-curator`
- **Sources:** https://www.nobelprize.org/prizes/physics/2015/summary/, https://en.wikipedia.org/wiki/Solar_neutrino_problem
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `0.0` chars)
- **Content reflection:** PASS (meaningful=True, category=True, noNav=True, noTautology=True, noDangling=True)
- **Reviewer notes:** editorialScore=98/100, pairingScore=98.0/100 -> APPROVED (>=95). Prompt solar neutrino escape + MSW oscillation vs 100-kyr delay myth.

## `rev-0081` — APPROVED -> MERGED AS `gmc-0075` (score: 98.0/100)

- **Truth 1:** Quantum tunneling merges light nuclei despite kinetic speeds falling far short of electrostatic repulsion.
- **Truth 2:** Slow weak-interaction beta decay inside diproton formation paces hydrogen consumption across 10 Gyr.
- **Lie:** Solar core heat pushes hot protons energetically above the classical Coulomb barrier directly.
- **Explanation:** At 15 million kelvin, average proton kinetic energies are ~1 keV—roughly a thousand times below the ~1 MeV Coulomb barrier—requiring quantum tunneling to fuse.
- **Difficulty / Tags:** `hard` / `astrophysics, fusion, quantum-tunneling`
- **Author credit:** `corvus-globe-curator`
- **Sources:** https://www.iter.org/sci/Fusion, https://en.wikipedia.org/wiki/Proton%E2%80%93proton_chain
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `9.0` chars)
- **Content reflection:** PASS (meaningful=True, category=True, noNav=True, noTautology=True, noDangling=True)
- **Reviewer notes:** editorialScore=98/100, pairingScore=98.0/100 -> APPROVED (>=95). Quantum tunneling + weak pp bottleneck vs classical barrier surmounting myth.

## `rev-0082` — APPROVED -> MERGED AS `gmc-0076` (score: 98.0/100)

- **Truth 1:** Catalytic carbon-nitrogen-oxygen loops dominate energy generation inside luminous suns exceeding 1.3 solar masses.
- **Truth 2:** Steep sixteenth-power temperature sensitivity drives convective central mixing inside heavy blue dwarfs.
- **Lie:** Every main-sequence star burns hydrogen exclusively via direct proton-proton chains regardless of core weight.
- **Explanation:** While low-mass stars like the Sun rely mostly on the proton-proton chain, stars above ~1.3 solar masses burn hydrogen primarily through the temperature-sensitive CNO cycle.
- **Difficulty / Tags:** `hard` / `astrophysics, cno-cycle, stellar-evolution`
- **Author credit:** `corvus-globe-curator`
- **Sources:** https://www.nobelprize.org/prizes/physics/1967/bethe/facts/, https://en.wikipedia.org/wiki/CNO_cycle
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `1.0` chars)
- **Content reflection:** PASS (meaningful=True, category=True, noNav=True, noTautology=True, noDangling=True)
- **Reviewer notes:** editorialScore=98/100, pairingScore=98.0/100 -> APPROVED (>=95). CNO cycle above ~1.3 M_sun & T^16 scaling vs pp-chain-only myth.

## `rev-0083` — APPROVED -> MERGED AS `gmc-0077` (score: 98.0/100)

- **Truth 1:** Steep mass-luminosity power laws drain hot O-type stars within mere millions of years.
- **Truth 2:** Fully convective dim interiors circulate outer fuel steadily, stretching main-sequence lifetimes past trillions.
- **Lie:** Massive blue supergiants outlive cool red dwarfs because gigantic spheres hold vastly larger hydrogen reserves.
- **Explanation:** Because luminosity scales roughly as M^3.5, massive stars burn their larger fuel reserves thousands of times faster and exhaust their cores millions of times sooner.
- **Difficulty / Tags:** `hard` / `astrophysics, stellar-lifetimes, hr-diagram`
- **Author credit:** `corvus-globe-curator`
- **Sources:** https://science.nasa.gov/universe/stars/, https://en.wikipedia.org/wiki/Mass%E2%80%93luminosity_relation
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `12.0` chars)
- **Content reflection:** PASS (meaningful=True, category=True, noNav=True, noTautology=True, noDangling=True)
- **Reviewer notes:** editorialScore=97/100, pairingScore=98.0/100 -> APPROVED (>=95). L~M^3.5 & convective red dwarfs vs massive stars living longer myth.

## `rev-0084` — APPROVED -> MERGED AS `gmc-0078` (score: 98.0/100)

- **Truth 1:** Pauli exclusion restricts degenerate electrons from sharing quantum states, halting compact gravitational contraction.
- **Truth 2:** Relativistic degeneracy sets the Chandrasekhar ceiling near 1.44 solar masses for carbon-oxygen remnants.
- **Lie:** Thermal gas pressure from hot atomic nuclei keeps cooling white dwarfs inflated against inward collapse.
- **Explanation:** White dwarfs have exhausted nuclear fuel and are supported by temperature-independent quantum electron degeneracy pressure rather than thermal gas pressure.
- **Difficulty / Tags:** `hard` / `astrophysics, white-dwarfs, chandrasekhar-limit`
- **Author credit:** `corvus-globe-curator`
- **Sources:** https://www.nobelprize.org/prizes/physics/1983/chandrasekhar/facts/, https://en.wikipedia.org/wiki/Chandrasekhar_limit
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `7.5` chars)
- **Content reflection:** PASS (meaningful=True, category=True, noNav=True, noTautology=True, noDangling=True)
- **Reviewer notes:** editorialScore=98/100, pairingScore=98.0/100 -> APPROVED (>=95). Electron degeneracy & Chandrasekhar limit vs thermal gas pressure myth.

## `rev-0085` — APPROVED -> MERGED AS `gmc-0079` (score: 98.0/100)

- **Truth 1:** Repulsive short-range strong forces alongside degenerate baryons stabilize superdense pulsar interiors against crushing gravity.
- **Truth 2:** Tolman-Oppenheimer-Volkoff equations place an upper stability limit near 2.2 solar masses.
- **Lie:** Neutron stars avoid collapsing into singularities primarily through lingering supernova thermal explosion heat.
- **Explanation:** Neutron stars are supported by quantum neutron degeneracy pressure and repulsive strong nuclear interactions, not residual thermal pressure.
- **Difficulty / Tags:** `hard` / `astrophysics, neutron-stars, tov-limit`
- **Author credit:** `corvus-globe-curator`
- **Sources:** https://imagine.gsfc.nasa.gov/science/objects/neutron_stars1.html, https://en.wikipedia.org/wiki/Tolman%E2%80%93Oppenheimer%E2%80%93Volkoff_limit
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `2.0` chars)
- **Content reflection:** PASS (meaningful=True, category=True, noNav=True, noTautology=True, noDangling=True)
- **Reviewer notes:** editorialScore=98/100, pairingScore=98.0/100 -> APPROVED (>=95). Strong force + neutron degeneracy & TOV vs thermal supernova heat myth.

## `rev-0086` — APPROVED -> MERGED AS `gmc-0080` (score: 98.0/100)

- **Truth 1:** Peak nuclear binding energy near mass-56 renders heavier fusion reactions strictly endothermic inside stellar interiors.
- **Truth 2:** Kilonova binary mergers supply extreme free-neutron fluxes driving rapid r-process platinum synthesis.
- **Lie:** Stable main-sequence stars quietly fuse iron cores directly into gold and uranium during peaceful burning.
- **Explanation:** Fusing elements heavier than iron absorbs rather than releases energy; gold and uranium form via neutron capture in supernovae, AGB stars, and neutron-star mergers.
- **Difficulty / Tags:** `hard` / `nucleosynthesis, r-process, kilonova`
- **Author credit:** `corvus-globe-curator`
- **Sources:** https://www.ligo.caltech.edu/news/ligo20171016, https://en.wikipedia.org/wiki/R-process
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `5.0` chars)
- **Content reflection:** PASS (meaningful=True, category=True, noNav=True, noTautology=True, noDangling=True)
- **Reviewer notes:** editorialScore=98/100, pairingScore=98.0/100 -> APPROVED (>=95). Iron binding peak & kilonova r-process vs quiet main-sequence iron-to-gold fusion.

## `rev-0087` — APPROVED -> MERGED AS `gmc-0081` (score: 98.0/100)

- **Truth 1:** Relativistic cosmic rays shatter interstellar carbon and oxygen nuclei into lighter fragments.
- **Truth 2:** Fragile lithium isotopes burn rapidly inside hot convective envelopes rather than accumulating deeply.
- **Lie:** Light chemical elements like beryllium and boron are synthesized exclusively inside quiescent red giant cores.
- **Explanation:** Stellar interiors destroy lithium, beryllium, and boron at relatively low temperatures; most cosmic beryllium and boron originate from interstellar cosmic-ray spallation.
- **Difficulty / Tags:** `hard` / `nucleosynthesis, spallation, cosmic-rays`
- **Author credit:** `corvus-globe-curator`
- **Sources:** https://imagine.gsfc.nasa.gov/science/toolbox/cosmic_rays1.html, https://en.wikipedia.org/wiki/Cosmic_ray_spallation
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `12.0` chars)
- **Content reflection:** PASS (meaningful=True, category=True, noNav=True, noTautology=True, noDangling=True)
- **Reviewer notes:** editorialScore=98/100, pairingScore=98.0/100 -> APPROVED (>=95). Cosmic-ray spallation of LiBeB vs red-giant-core synthesis myth.

## `rev-0088` — APPROVED -> MERGED AS `gmc-0082` (score: 98.0/100)

- **Truth 1:** Spectroscopists classify every atomic species heavier than helium as a metal in stellar atmospheres.
- **Truth 2:** Ancient Population II halo stars display markedly weaker absorption lines than young disk suns.
- **Lie:** Astronomical metallicity counts solely conductive transition elements like copper, iron, and silver.
- **Explanation:** In astronomy, 'metals' encompass all elements heavier than hydrogen and helium—including oxygen, carbon, nitrogen, and neon—regardless of electrical conductivity.
- **Difficulty / Tags:** `hard` / `astrophysics, metallicity, spectroscopy`
- **Author credit:** `corvus-globe-curator`
- **Sources:** https://astronomy.swin.edu.au/cosmos/M/Metallicity, https://en.wikipedia.org/wiki/Metallicity
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `2.5` chars)
- **Content reflection:** PASS (meaningful=True, category=True, noNav=True, noTautology=True, noDangling=True)
- **Reviewer notes:** editorialScore=97/100, pairingScore=98.0/100 -> APPROVED (>=95). Astronomical metallicity (>He) vs conductive-metals-only myth.

## `rev-0089` — APPROVED -> MERGED AS `gmc-0083` (score: 98.0/100)

- **Truth 1:** Lin-Shu density waves propagate around galactic disks as quasi-stationary gravitational compression patterns.
- **Truth 2:** Shocked molecular gas clouds passing through dense lanes ignite short-lived luminous OB clusters.
- **Lie:** Spiral galaxy arms spin like rigid solid spokes locking the same permanent stars inside them forever.
- **Explanation:** Stars orbit around galactic centers at different speeds than spiral density waves, repeatedly entering, illuminating, and exiting spiral arms over cosmic epochs.
- **Difficulty / Tags:** `hard` / `galaxies, spiral-arms, density-waves`
- **Author credit:** `corvus-globe-curator`
- **Sources:** https://science.nasa.gov/universe/galaxies/, https://en.wikipedia.org/wiki/Density_wave_theory
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `2.0` chars)
- **Content reflection:** PASS (meaningful=True, category=True, noNav=True, noTautology=True, noDangling=True)
- **Reviewer notes:** editorialScore=98/100, pairingScore=98.0/100 -> APPROVED (>=95). Lin-Shu spiral density waves vs rigid material spokes myth.

## `rev-0090` — APPROVED -> MERGED AS `gmc-0084` (score: 97.5/100)

- **Truth 1:** Atomic Dark Ages gas filled intergalactic space long before the earliest luminous quasars ignited.
- **Truth 2:** Ultraviolet radiation from nascent galaxies stripped bound electrons roughly half a billion years later.
- **Lie:** Following primordial recombination, cosmic hydrogen stayed permanently ionized without ever forming neutral atoms.
- **Explanation:** Hydrogen turned neutral at recombination (z ≈ 1100) for hundreds of millions of years during the Dark Ages until early stars and quasars reionized it.
- **Difficulty / Tags:** `hard` / `cosmology, reionization, dark-ages`
- **Author credit:** `corvus-globe-curator`
- **Sources:** https://webbtelescope.org/contents/articles/what-was-the-epoch-of-reionization, https://en.wikipedia.org/wiki/Reionization
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `13.0` chars)
- **Content reflection:** PASS (meaningful=True, category=True, noNav=True, noTautology=True, noDangling=True)
- **Reviewer notes:** editorialScore=98/100, pairingScore=97.5/100 -> APPROVED (>=95). Cosmic Dark Ages neutral H & Epoch of Reionization vs permanently ionized myth.

## `rev-0091` — APPROVED -> MERGED AS `gmc-0085` (score: 98.0/100)

- **Truth 1:** Relativistic accretion disks convert infalling gas potential into radiation far more efficiently than nuclear fusion.
- **Truth 2:** Blandford-Znajek magnetic torque extracts rotational spin power from black holes to launch collimated jets.
- **Lie:** Active galactic nuclei outshine host galaxies by annihilating trapped dark matter inside central singularities.
- **Explanation:** Quasars and AGN are powered by gravitational potential energy released as magnetized baryonic gas spirals inward through relativistic accretion disks.
- **Difficulty / Tags:** `hard` / `galaxies, agn, quasars`
- **Author credit:** `corvus-globe-curator`
- **Sources:** https://imagine.gsfc.nasa.gov/science/objects/active_galaxies1.html, https://en.wikipedia.org/wiki/Active_galactic_nucleus
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `1.0` chars)
- **Content reflection:** PASS (meaningful=True, category=True, noNav=True, noTautology=True, noDangling=True)
- **Reviewer notes:** editorialScore=98/100, pairingScore=98.0/100 -> APPROVED (>=95). Accretion-disk & Blandford-Znajek AGN engine vs dark-matter burning myth.

## `rev-0092` — APPROVED -> MERGED AS `gmc-0086` (score: 98.0/100)

- **Truth 1:** Prior supernovae and asymptotic giant branch winds enriched the protosolar cloud with heavy rocky isotopes.
- **Truth 2:** Angular momentum conservation flattened collapsing interstellar gas into a rotating equatorial circumstellar disk.
- **Lie:** The Solar System condensed straight out of pristine Big Bang hydrogen containing zero recycled stellar ash.
- **Explanation:** Heavy elements like oxygen, silicon, iron, and gold in Earth and the Sun prove the Solar System formed from gas enriched by earlier generations of stars.
- **Difficulty / Tags:** `hard` / `solar-system, nebular-hypothesis, nucleosynthesis`
- **Author credit:** `corvus-globe-curator`
- **Sources:** https://science.nasa.gov/solar-system/solar-system-facts/, https://en.wikipedia.org/wiki/Nebular_hypothesis
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `3.5` chars)
- **Content reflection:** PASS (meaningful=True, category=True, noNav=True, noTautology=True, noDangling=True)
- **Reviewer notes:** editorialScore=97/100, pairingScore=98.0/100 -> APPROVED (>=95). Solar nebula recycled enrichment & disk flattening vs pristine Big Bang gas myth.

## `rev-0093` — APPROVED -> MERGED AS `gmc-0087` (score: 98.0/100)

- **Truth 1:** Volatile water and methane condensed into icy grains beyond the protoplanetary frost line.
- **Truth 2:** Abundant planetesimals outside the snow radius enabled rapid runaway gas accretion around giant cores.
- **Lie:** Inner rocky worlds formed near the Sun because gravity pulled heavy iron inward while repelling hydrogen.
- **Explanation:** Gravity attracts all elements equally; inner planets lack massive hydrogen envelopes because high temperatures inside the frost line prevented ices from condensing into huge cores.
- **Difficulty / Tags:** `hard` / `planetary-science, frost-line, accretion`
- **Author credit:** `corvus-globe-curator`
- **Sources:** https://science.nasa.gov/exoplanets/how-planets-form/, https://en.wikipedia.org/wiki/Frost_line_(astrophysics)
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `9.0` chars)
- **Content reflection:** PASS (meaningful=True, category=True, noNav=True, noTautology=True, noDangling=True)
- **Reviewer notes:** editorialScore=97/100, pairingScore=98.0/100 -> APPROVED (>=95). Frost line & core accretion vs gravity repelling hydrogen myth.

## `rev-0094` — APPROVED -> MERGED AS `gmc-0088` (score: 98.0/100)

- **Truth 1:** Uranium-lead concordia curves in Jack Hills zircons constrain crustal crystallization past 4.3 Gyr.
- **Truth 2:** Calcium-aluminum inclusions inside chondritic meteorites establish Solar System birth 4,567 million years ago.
- **Lie:** Radiocarbon fourteen dating measures Earth's 4.54-billion-year planetary age from igneous basalt rocks.
- **Explanation:** Carbon-14 has a 5,730-year half-life useful only back to ~50,000 years in organic material; billion-year planetary ages rely on uranium-lead and rubidium-strontium dating.
- **Difficulty / Tags:** `hard` / `geochronology, radiometric-dating, planetary-evolution`
- **Author credit:** `corvus-globe-curator`
- **Sources:** https://pubs.usgs.gov/gip/geotime/age.html, https://en.wikipedia.org/wiki/Age_of_Earth
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `1.5` chars)
- **Content reflection:** PASS (meaningful=True, category=True, noNav=True, noTautology=True, noDangling=True)
- **Reviewer notes:** editorialScore=96/100, pairingScore=98.0/100 -> APPROVED (>=95). U-Pb concordia/meteorite dating vs radiocarbon dating Earth's age myth.

## `rev-0095` — APPROVED -> MERGED AS `gmc-0089` (score: 98.0/100)

- **Truth 1:** Apollo silicate samples share nearly indistinguishable oxygen isotope ratios with terrestrial mantle rocks.
- **Truth 2:** System angular momentum fits an oblique giant collision with a Mars-sized protoplanet named Theia.
- **Lie:** Earth's Moon entered orbit intact via gentle gravitational capture of a wandering icy Kuiper dwarf planet.
- **Explanation:** Intact capture struggles to dissipate orbital energy or explain the Moon's tiny iron core and identical oxygen isotopes; the giant-impact model explains all three.
- **Difficulty / Tags:** `hard` / `planetary-evolution, moon, giant-impact`
- **Author credit:** `corvus-globe-curator`
- **Sources:** https://science.nasa.gov/moon/formation/, https://en.wikipedia.org/wiki/Giant-impact_hypothesis
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `3.5` chars)
- **Content reflection:** PASS (meaningful=True, category=True, noNav=True, noTautology=True, noDangling=True)
- **Reviewer notes:** editorialScore=97/100, pairingScore=98.0/100 -> APPROVED (>=95). Giant-impact oxygen isotopes & angular momentum vs Kuiper capture myth.

## `rev-0096` — APPROVED -> MERGED AS `gmc-0090` (score: 98.0/100)

- **Truth 1:** Early magma oceans allowed dense metallic liquid droplets to sink rapidly during initial accretion.
- **Truth 2:** Gravitational potential release during metal segregation supplied vast internal heating across young terrestrial interiors.
- **Lie:** Heavy molten iron migrated gradually into Earth's central core over the past million years beneath cool continents.
- **Explanation:** Planetary iron differentiation (the iron catastrophe) occurred within the first tens of millions of years of Solar System history (~4.5 Gyr ago), not recently.
- **Difficulty / Tags:** `hard` / `planetary-evolution, differentiation, geophysics`
- **Author credit:** `corvus-globe-curator`
- **Sources:** https://en.wikipedia.org/wiki/Planetary_differentiation, https://pubs.usgs.gov/gip/interior/
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `4.0` chars)
- **Content reflection:** PASS (meaningful=True, category=True, noNav=True, noTautology=True, noDangling=True)
- **Reviewer notes:** editorialScore=97/100, pairingScore=98.0/100 -> APPROVED (>=95). Early magma-ocean core differentiation vs recent million-year sinking myth.

## `rev-0097` — APPROVED -> MERGED AS `gmc-0091` (score: 98.0/100)

- **Truth 1:** Central helium buildup raises mean molecular weight, brightening the Sun roughly 30% since zero-age ignition.
- **Truth 2:** Carbonate-silicate weathering feedbacks stabilized ancient terrestrial oceans beneath dimmer primordial sunshine.
- **Lie:** Solar luminosity has steadily dimmed by thirty percent over four billion years as hydrogen fuel ran low.
- **Explanation:** As core hydrogen converts to helium, rising core density and temperature cause main-sequence stars like the Sun to brighten gradually (~30% over 4.5 billion years).
- **Difficulty / Tags:** `hard` / `planetary-evolution, faint-young-sun, stellar-evolution`
- **Author credit:** `corvus-globe-curator`
- **Sources:** https://science.nasa.gov/sun/facts/, https://en.wikipedia.org/wiki/Faint_young_Sun_paradox
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `7.0` chars)
- **Content reflection:** PASS (meaningful=True, category=True, noNav=True, noTautology=True, noDangling=True)
- **Reviewer notes:** editorialScore=98/100, pairingScore=98.0/100 -> APPROVED (>=95). Sun brightening + carbonate-silicate thermostat vs Sun dimming 30% myth.

## `rev-0098` — APPROVED -> MERGED AS `gmc-0092` (score: 98.0/100)

- **Truth 1:** Seafloor spreading and subduction recycle typical basaltic lithosphere completely within 200 million years.
- **Truth 2:** Buoyant granitic continental cratons preserve ancient crustal blocks exceeding 3.5 Gyr across shields.
- **Lie:** Deep Pacific oceanic crust preserves untouched primordial basalt dating back over four billion years.
- **Explanation:** Subduction continuously recycles dense oceanic plates back into the mantle, making nearly all seafloor basalt younger than ~200 million years unlike ancient continental cratons.
- **Difficulty / Tags:** `hard` / `planetary-evolution, plate-tectonics, geochronology`
- **Author credit:** `corvus-globe-curator`
- **Sources:** https://pubs.usgs.gov/gip/dynamic/dynamic.html, https://en.wikipedia.org/wiki/Oceanic_crust
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `3.5` chars)
- **Content reflection:** PASS (meaningful=True, category=True, noNav=True, noTautology=True, noDangling=True)
- **Reviewer notes:** editorialScore=97/100, pairingScore=98.0/100 -> APPROVED (>=95). Oceanic crust <200 Myr recycling vs 4-Gyr Pacific floor myth.

## `rev-0099` — APPROVED -> MERGED AS `gmc-0093` (score: 98.0/100)

- **Truth 1:** Constant-flux circumstellar radii scale outward proportionally with the square root of stellar luminosity.
- **Truth 2:** Tidal synchronization around dim red dwarfs locks planetary daysides permanently toward flaring M-type hosts.
- **Lie:** Every rocky exoplanet inside its star's habitable zone automatically sustains liquid oceans and breathable air.
- **Explanation:** The habitable zone only marks where stellar flux could permit surface liquid water given suitable atmospheric pressure and greenhouse gases—not a guarantee of oceans or oxygen.
- **Difficulty / Tags:** `hard` / `exoplanets, habitable-zone, planetary-science`
- **Author credit:** `corvus-globe-curator`
- **Sources:** https://exoplanets.nasa.gov/what-is-an-exoplanet/what-is-the-habitable-zone/, https://en.wikipedia.org/wiki/Circumstellar_habitable_zone
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `3.5` chars)
- **Content reflection:** PASS (meaningful=True, category=True, noNav=True, noTautology=True, noDangling=True)
- **Reviewer notes:** editorialScore=96/100, pairingScore=98.0/100 -> APPROVED (>=95). Habitable zone L^1/2 scaling & M-dwarf tidal locking vs guaranteed oceans/oxygen.

## `rev-0100` — APPROVED -> MERGED AS `gmc-0094` (score: 98.0/100)

- **Truth 1:** Exponential de Sitter horizons will eventually redshift remote spirals past electromagnetic observability.
- **Truth 2:** Mutual gravity binds Milky Way and Andromeda into one merged elliptical remnant inside expanding void.
- **Lie:** Under accelerating dark energy, distant galaxies beyond our Local Group steadily brighten and crowd closer overhead.
- **Explanation:** Accelerating expansion pushes unbound galaxies away at ever-increasing speeds, causing them to redshift, dim, and eventually vanish beyond the cosmic event horizon.
- **Difficulty / Tags:** `hard` / `cosmology, cosmic-future, dark-energy`
- **Author credit:** `corvus-globe-curator`
- **Sources:** https://www.mso.anu.edu.au/~charley/papers/LineweaverDavisSciAm.pdf, https://en.wikipedia.org/wiki/Future_of_an_expanding_universe
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `12.0` chars)
- **Content reflection:** PASS (meaningful=True, category=True, noNav=True, noTautology=True, noDangling=True)
- **Reviewer notes:** editorialScore=97/100, pairingScore=98.0/100 -> APPROVED (>=95). De Sitter horizon & Milkomeda isolation vs distant galaxies brightening/crowding.

