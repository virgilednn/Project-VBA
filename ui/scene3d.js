(function () {
  'use strict';

  const HOME_RX = -18;
  const HOME_RY = -32;
  const HOME_ZOOM = 1;
  const RX_MIN = -78;
  const RX_MAX = 12;
  const ZOOM_MIN = 0.7;
  const ZOOM_MAX = 1.5;
  const ZOOM_STEP = 0.05;

  function clamp(value, min, max) {
    return Math.min(max, Math.max(min, value));
  }

  function round2(value) {
    return Math.round(value * 100) / 100;
  }

  function isInteractive(target) {
    return Boolean(
      target &&
        target.closest &&
        target.closest(
          '.pallet3d, [role="button"], button, a, input, select, textarea, label'
        )
    );
  }

  function setupScene(scene) {
    const stage = scene.querySelector('.scene3d-stage');
    if (!stage) return;
    const viewport = scene.querySelector('[data-3d-viewport]');
    const zoomInput = scene.querySelector('[data-3d-zoom]');
    const resetBtn = scene.querySelector('[data-3d-reset]');

    let rx = HOME_RX;
    let ry = HOME_RY;
    let zoom = HOME_ZOOM;
    let drag = null;

    function apply() {
      stage.style.setProperty('--rx', round2(rx) + 'deg');
      stage.style.setProperty('--ry', round2(ry) + 'deg');
      stage.style.setProperty('--zoom', String(round2(zoom)));
      if (zoomInput) {
        const current = Number(zoomInput.value);
        if (!Number.isFinite(current) || Math.abs(current - zoom) > 0.001) {
          zoomInput.value = String(round2(zoom));
        }
      }
    }

    function setZoom(value) {
      const next = Number(value);
      if (!Number.isFinite(next)) return;
      zoom = round2(clamp(next, ZOOM_MIN, ZOOM_MAX));
      apply();
    }

    function reset() {
      rx = HOME_RX;
      ry = HOME_RY;
      zoom = HOME_ZOOM;
      apply();
    }

    if (zoomInput) {
      zoomInput.addEventListener('input', () => setZoom(zoomInput.value));
    }

    if (resetBtn) {
      resetBtn.addEventListener('click', reset);
    }

    if (viewport) {
      viewport.addEventListener('pointerdown', event => {
        if (event.pointerType === 'mouse' && event.button !== 0) return;
        if (isInteractive(event.target)) return;
        drag = {
          id: event.pointerId,
          x: event.clientX,
          y: event.clientY,
          rx: rx,
          ry: ry,
        };
        if (viewport.setPointerCapture && event.pointerId !== undefined) {
          try {
            viewport.setPointerCapture(event.pointerId);
          } catch (error) {
            /* capture non disponible */
          }
        }
        viewport.classList.add('is-dragging');
      });

      viewport.addEventListener('pointermove', event => {
        if (!drag) return;
        if (drag.id !== undefined && event.pointerId !== drag.id) return;
        if (event.cancelable) event.preventDefault();
        const dx = event.clientX - drag.x;
        const dy = event.clientY - drag.y;
        ry = drag.ry + dx * 0.4;
        rx = clamp(drag.rx - dy * 0.3, RX_MIN, RX_MAX);
        apply();
      });

      const endDrag = event => {
        if (!drag) return;
        if (
          event &&
          drag.id !== undefined &&
          event.pointerId !== undefined &&
          event.pointerId !== drag.id
        ) {
          return;
        }
        if (viewport.releasePointerCapture && drag.id !== undefined) {
          try {
            viewport.releasePointerCapture(drag.id);
          } catch (error) {
            /* capture déjà libérée */
          }
        }
        drag = null;
        viewport.classList.remove('is-dragging');
      };

      viewport.addEventListener('pointerup', endDrag);
      viewport.addEventListener('pointercancel', endDrag);
      viewport.addEventListener('lostpointercapture', () => {
        drag = null;
        viewport.classList.remove('is-dragging');
      });

      viewport.addEventListener(
        'wheel',
        event => {
          event.preventDefault();
          const step = event.deltaY < 0 ? ZOOM_STEP : event.deltaY > 0 ? -ZOOM_STEP : 0;
          if (step !== 0) setZoom(zoom + step);
        },
        { passive: false }
      );

      viewport.addEventListener('keydown', event => {
        if (event.altKey || event.ctrlKey || event.metaKey) return;
        if (isInteractive(event.target)) return;
        switch (event.key) {
          case 'ArrowLeft':
            ry -= 10;
            apply();
            break;
          case 'ArrowRight':
            ry += 10;
            apply();
            break;
          case 'ArrowUp':
            rx = clamp(rx + 8, RX_MIN, RX_MAX);
            apply();
            break;
          case 'ArrowDown':
            rx = clamp(rx - 8, RX_MIN, RX_MAX);
            apply();
            break;
          case '+':
          case '=':
            setZoom(zoom + ZOOM_STEP);
            break;
          case '-':
          case '_':
            setZoom(zoom - ZOOM_STEP);
            break;
          case '0':
            reset();
            break;
          default:
            return;
        }
        event.preventDefault();
      });
    }

    apply();
  }

  const scenes = document.querySelectorAll('[data-scene3d]');
  for (const scene of scenes) setupScene(scene);
})();
