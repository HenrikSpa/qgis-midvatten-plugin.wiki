FROM qgis/qgis:4.2.2
# QGIS 4.2.2 / Qt 6.9 / PyQt 6.9. Verified 2026-09-01: plugin needs pandas and QtWebEngine.
RUN apt-get update -qq \
 && apt-get install -y -qq --no-install-recommends python3-pyqt6.qtwebengine xvfb zip \
 && rm -rf /var/lib/apt/lists/*
RUN pip install --no-cache-dir --break-system-packages pandas
ENV LANG=C.UTF-8 LC_ALL=C.UTF-8 PYTHONPATH=/usr/share/qgis/python:/plugin/_pkgroot:/wiki QT_LOGGING_RULES="*.debug=false"
RUN mkdir -p /work/profiles/shot/python/plugins && ln -s /plugin /work/profiles/shot/python/plugins/midvatten && chmod -R a+rwx /work
WORKDIR /wiki
