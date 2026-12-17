# The published un-subscribird 0.31.0 image, with the five files changed on sh4dgun/unsubscribird branch
# dev/empty-miss: a moving clip the model calls Empty needs a sure model and no detector box (0.31.0-1), and the
# LM Studio pre-label prompt lists the species confirmed at this feeder (0.31.0-2); LM Studio never overrides a sure
# model and its Female/Male names map to the listed species (0.31.0-3). Nothing else differs.
ARG BUILD_FROM
FROM ${BUILD_FROM}
COPY wbs/config.py wbs/prefs.py wbs/recognition.py wbs/prelabel.py wbs/main.py /app/wbs/
