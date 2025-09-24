NEARBY_SOLAR_NEIGHBORHOOD = """
SELECT TOP 50000
  source_id, ra, dec, parallax, parallax_error,
  pmra, pmdec, radial_velocity,
  phot_g_mean_mag, bp_rp, ruwe
FROM gaiadr3.gaia_source
WHERE parallax > 5          -- ~ <= 200 pc
  AND parallax_over_error > 10
  AND ruwe < 1.4
"""

HR_FIELD = """
SELECT TOP 50000
  source_id, ra, dec, parallax, parallax_error,
  phot_g_mean_mag, phot_bp_mean_mag, phot_rp_mean_mag,
  bp_rp, ruwe
FROM gaiadr3.gaia_source
WHERE parallax_over_error > 10
  AND ruwe < 1.4
"""

HIGH_PROPER_MOTION = """
SELECT TOP 50000
  source_id, ra, dec, parallax, pmra, pmdec, sqrt(pmra*pmra + pmdec*pmdec) AS pm
FROM gaiadr3.gaia_source
WHERE sqrt(pmra*pmra + pmdec*pmdec) > 50  -- mas/yr threshold
ORDER BY pm DESC
"""

# Registry for scripts/UI
PRESETS = {
    "nearby_solar_neighborhood": NEARBY_SOLAR_NEIGHBORHOOD,
    "hr_field": HR_FIELD,
    "high_proper_motion": HIGH_PROPER_MOTION,
}
