/* UMR candidate: numeric local-Euler animation export with literal key times.
 * No network, filesystem access, global monkeypatch, snapping, or model edits.
 * Not automatically installed. Real editor import/dialog checks remain required.
 */
(function () {
    'use strict';
    function failure(code, message) { const e = new Error(message); e.code = code; return e; }
    function error(code, message) { throw failure(code, message); }
    function check(value, code, message) { if (!value) error(code, message); }
    function name(value) {
        check(typeof value === 'string' && value.trim() && !['__proto__', 'prototype', 'constructor'].includes(value),
            'INVALID_NAME', 'Ungültiger oder unsicherer Animations-/Knochenname.');
        return value;
    }
    function number(value) {
        if (typeof value === 'string') {
            check(/^[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:e[+-]?\d+)?$/i.test(value.trim()),
                'NONNUMERIC_VALUE', 'Nur feste Zahlen, keine Molang-Ausdrücke, werden unterstützt.');
            value = Number(value);
        }
        check(typeof value === 'number' && Number.isFinite(value), 'NONFINITE_VALUE', 'Ein Animationswert ist keine endliche Zahl.');
        return value;
    }
    function compile(source) {
        // explicit throw (not check()) so static analysis sees the guard before the property reads below
        if (!source || !Array.isArray(source.animations) || !source.animations.length)
            throw failure('NO_ANIMATIONS', 'Es sind keine unterstützten Animationen vorhanden.');
        check(source.meta && source.meta.format_version === '5.0' && ['free', 'geckolib_model'].includes(source.meta.model_format),
            'SOURCE_SEMANTICS', 'Der Export erwartet die positiven internen Blockbench-5-Koordinaten.');
        const groups = new Map(), names = new Set();
        function add(group) {
            if (!group || typeof group.uuid !== 'string' || !group.uuid)
                throw failure('INVALID_GROUP', 'Ein Knochen besitzt keine UUID.');
            const n = name(group.name);
            if (groups.has(group.uuid)) {
                check(groups.get(group.uuid) === n, 'GROUP_CONFLICT', 'Eine Knochen-UUID hat widersprüchliche Namen.');
                return;
            }
            check(!names.has(n), 'DUPLICATE_BONE_NAME', 'Knochennamen müssen eindeutig sein.');
            groups.set(group.uuid, n); names.add(n);
        }
        for (const group of source.groups || []) add(group);
        function walk(items) {
            for (const item of items || []) if (item && typeof item === 'object') {
                if (item.name !== undefined) add(item);
                walk(item.children);
            }
        }
        walk(source.outliner);
        check(groups.size, 'NO_GROUPS', 'Die Animation besitzt keine eindeutige Knochenzuordnung.');
        const animations = Object.create(null);
        for (const clip of source.animations) {
            const clipName = name(clip.name);
            check(!Object.hasOwn(animations, clipName), 'DUPLICATE_CLIP', 'Animationsnamen müssen eindeutig sein.');
            check(typeof clip.length === 'number' && Number.isFinite(clip.length) && clip.length > 0,
                'INVALID_DURATION', 'Die Animationsdauer muss eine positive endliche Zahl sein.');
            check(['once', 'loop', 'hold'].includes(clip.loop), 'INVALID_LOOP', 'Unbekannter Wiederholungsmodus.');
            check(clip.override === undefined || typeof clip.override === 'boolean',
                'INVALID_OVERRIDE', 'Der Überschreibungsmodus muss ein Wahrheitswert sein.');
            for (const field of ['anim_time_update', 'blend_weight', 'start_delay', 'loop_delay']) {
                check(clip[field] === undefined || clip[field] === null || clip[field] === '',
                    'CUSTOM_CLOCK', 'Eigene Zeit-/Misch-Ausdrücke werden nicht stillschweigend exportiert.');
            }
            check(!clip.markers?.length, 'MARKERS_UNSUPPORTED', 'Timeline-Markierungen brauchen einen getrennt geprüften Export.');
            const output = {};
            if (clip.loop === 'loop') output.loop = true;
            if (clip.loop === 'hold') output.loop = 'hold_on_last_frame';
            output.animation_length = clip.length;
            if (clip.override) output.override_previous_animation = true;
            output.bones = Object.create(null);
            for (const [id, animator] of Object.entries(clip.animators || {})) {
                check(animator.type === 'bone' && !animator.rotation_global && !animator.quaternion_interpolation,
                    'ANIMATOR_UNSUPPORTED', 'Nur lokale Euler-Knochenanimationen werden unterstützt.');
                check(groups.has(id) && (!animator.name || animator.name === groups.get(id)),
                    'BONE_BINDING', 'Eine Animator-UUID passt nicht zum Knochen.');
                check(Array.isArray(animator.keyframes), 'INVALID_KEYS', 'Eine Schlüsselliste fehlt.');
                if (!animator.keyframes.length) continue;
                const bone = output.bones[groups.get(id)] = Object.create(null);
                for (const channel of ['rotation', 'position', 'scale']) {
                    const keys = animator.keyframes.filter(k => k.channel === channel).slice().sort((a, b) => a.time - b.time);
                    if (!keys.length) continue;
                    const values = Object.create(null), used = new Set();
                    for (const key of keys) {
                        check(typeof key.time === 'number' && Number.isFinite(key.time) && key.time >= 0 && key.time <= clip.length,
                            'INVALID_TIME', 'Ein Schlüssel liegt ausserhalb der Animationsdauer.');
                        check(!used.has(key.time), 'DUPLICATE_TIME', 'Ein Kanal enthält doppelte Schlüsselzeiten.'); used.add(key.time);
                        check((key.interpolation || 'linear') === 'linear' && (!key.easing || key.easing === 'linear') && !key.bezier && !key.easingArgs?.length,
                            'CURVE_UNSUPPORTED', 'Nichtlineare Kurven werden nicht stillschweigend vereinfacht.');
                        const points = key.data_points;
                        if (!Array.isArray(points) || points.length !== 1)
                            throw failure('MULTI_POINT', 'Ein Schlüssel muss genau einen Zahlenvektor besitzen.');
                        const point = points[0];
                        const vector = ['x', 'y', 'z'].map(axis => number(point[axis]));
                        if (channel === 'position' || channel === 'rotation') vector[0] = -vector[0];
                        if (channel === 'rotation') vector[1] = -vector[1];
                        const timecode = Number.isInteger(key.time) ? key.time + '.0' : String(key.time);
                        values[timecode] = {vector, easing: 'linear'};
                    }
                    bone[channel] = keys.length === 1 ? values[Object.keys(values)[0]] : values;
                }
                check(animator.keyframes.every(k => ['rotation', 'position', 'scale'].includes(k.channel)),
                    'CHANNEL_UNSUPPORTED', 'Ein unbekannter Kanal darf nicht verloren gehen.');
            }
            if (!Object.keys(output.bones).length) delete output.bones;
            animations[clipName] = output;
        }
        return {format_version: '1.8.0', animations};
    }
    function snapshotEditor(host) {
        const format = host.Format, groupApi = host.Group, animationApi = host.Animation;
        if (!host.Project || !format || !['free', 'geckolib_model'].includes(format.id))
            throw failure('EDITOR_FORMAT', 'Ein unterstütztes UMR-Animationsprojekt muss geöffnet sein.');
        if (!animationApi || !Array.isArray(animationApi.all) || !groupApi || !Array.isArray(groupApi.all))
            throw failure('EDITOR_API', 'Die Animationsschnittstelle ist nicht verfügbar.');
        return {meta: {format_version: '5.0', model_format: format.id},
            groups: groupApi.all.map(g => ({uuid: g.uuid, name: g.name})),
            animations: animationApi.all.map(a => {
                check(typeof a.getUndoCopy === 'function', 'EDITOR_SERIALIZER', 'Eine Animation kann nicht verlustfrei gelesen werden.');
                return a.getUndoCopy({absolute_paths: false});
            })};
    }
    const api = Object.freeze({compile, snapshotEditor});
    if (typeof Blockbench === 'undefined') {
        if (typeof module === 'object' && module.exports) module.exports = api;
        return;
    }
    let action;
    Plugin.register('umr_lossless_animation_export', {
        title: 'UMR Lossless Animation Export', author: 'UMR project', version: '0.1.0',
        min_version: '5.2.2', variant: 'desktop', icon: 'file_download',
        description: 'Getrennter numerischer UMR-Export ohne Timeline-Rundung; keine Änderung des globalen Zeitrasters.',
        onload() {
            action = new Action('umr_lossless_animation_export', {
                name: 'UMR: Animationen verlustfrei exportieren', icon: 'file_download',
                condition: () => typeof Project !== 'undefined' && !!Project && ['free', 'geckolib_model'].includes(Format.id) && Animation.all.length > 0,
                click() {
                    try {
                        const result = api.compile(api.snapshotEditor({Project, Format, Animation, Group}));
                        Blockbench.export({resource_id: 'umr_lossless_animation', type: 'UMR GeckoLib Animation', extensions: ['json'],
                            name: (Project.name || 'umr-model') + '.animation', content: JSON.stringify(result, null, 2)});
                    } catch (e) {
                        Blockbench.showMessageBox({title: 'UMR-Export nicht ausgeführt', message: e.message, icon: 'error'});
                    }
                }
            });
            MenuBar.addAction(action, 'file.export');
        },
        onunload() { if (action) action.delete(); }
    });
})();
