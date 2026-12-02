(() => {
  'use strict';

  const els = Object.fromEntries([
    'pair-panel','pair-form','pair-code','pair-message','workspace','loading-state','error-state','error-copy','retry-button',
    'target-select','project-state','project-file','slot-wrap','slot-select','upload-message','upload-note','spool-list','selection-summary','prepare-button','prepare-note','prepare-message','jobs-list','jobs-empty','jobs-count','jobs-scope','jobs-history-toggle','toast',
    'spool-manager','spool-form','spool-form-message','managed-spool-list','spool-preset','spool-material','spool-diameter','spool-profile-note','edit-spool-button','spool-label-link'
  ].map(id => [id.replace(/-([a-z])/g, (_, letter) => letter.toUpperCase()), document.getElementById(id)]));

  let state = null;
  let selectedSpoolId = null;
  let selectedSlot = 0;
  const prepareRequestIds = new Map();
  let scanResolutionDone = false;
  let showAllJobs = false;
  let toastTimer = null;
  let createRequestId = null;
  const scannedSpoolId = decodeURIComponent(location.pathname.match(/^\/s\/([^/]+)\/?$/)?.[1] || '');
  const isMacLocalPage = ['localhost', '127.0.0.1', '::1'].includes(location.hostname);
  const swatchColors = { orange: '#e99a50', blue: '#739eb4', pink: '#d78c9b', green: '#83a77f', black: '#414844', white: '#e9e6dc' };

  function randomId() {
    if (globalThis.crypto?.randomUUID) return crypto.randomUUID();
    const bytes = new Uint8Array(16);
    if (globalThis.crypto?.getRandomValues) crypto.getRandomValues(bytes);
    else for (let i = 0; i < bytes.length; i++) bytes[i] = Math.floor(Math.random() * 256);
    bytes[6] = (bytes[6] & 0x0f) | 0x40;
    bytes[8] = (bytes[8] & 0x3f) | 0x80;
    return [...bytes].map((b, i) => `${i === 4 || i === 6 || i === 8 || i === 10 ? '-' : ''}${b.toString(16).padStart(2, '0')}`).join('');
  }

  async function api(path, options = {}) {
    const response = await fetch(path, { credentials: 'same-origin', ...options, headers: { ...(options.body instanceof ArrayBuffer || options.body instanceof Blob ? {} : { 'Content-Type': 'application/json' }), ...(options.headers || {}) } });
    const type = response.headers.get('content-type') || '';
    const data = type.includes('application/json') ? await response.json() : null;
    if (!response.ok) { const error = new Error(data?.error || `Request failed (${response.status})`); error.status = response.status; throw error; }
    return data;
  }

  function showToast(message) {
    els.toast.textContent = message;
    els.toast.classList.add('show');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => els.toast.classList.remove('show'), 3200);
  }

  function setMessage(node, message, good = false) {
    node.textContent = message || '';
    node.classList.toggle('message-good', Boolean(good));
  }

  function currentTarget() {
    return state?.targets?.find(target => target.id === els.targetSelect.value) || null;
  }

  function currentProject(target = currentTarget()) {
    return target?.project || null;
  }

  function getSpool() {
    return state?.spools?.find(spool => spool.id === selectedSpoolId) || null;
  }

  function safeText(value, fallback = '') {
    return value == null || value === '' ? fallback : String(value);
  }

  function validHttpUrl(value) {
    try { const url = new URL(value); return ['http:', 'https:'].includes(url.protocol) ? url.href : ''; } catch { return ''; }
  }

  function renderSpoolDetails(spool, details) {
    details.replaceChildren();
    const heading = document.createElement('strong');
    heading.textContent = `${safeText(spool.brand)} ${safeText(spool.color_name)} · ${spool.diameter_mm} mm · ${spool.nominal_weight_g} g`;
    const summary = document.createElement('p');
    summary.textContent = `${safeText(spool.material)} · ${safeText(spool.profile_status, 'No preset mapped')}. ${safeText(spool.profile_summary)} ${safeText(spool.profile_note)}`;
    details.append(heading, summary);
    const source = validHttpUrl(spool.source_url);
    if (source) { const link = document.createElement('a'); link.href = source; link.target = '_blank'; link.rel = 'noopener noreferrer'; link.textContent = 'Product listing ↗'; details.append(link); }
    for (const [url, label] of [[spool.guide_url, 'Manufacturer guide ↗'], [spool.profile_source_url, 'Preset source ↗']]) {
      const safeUrl = validHttpUrl(url); if (safeUrl) { const link = document.createElement('a'); link.href = safeUrl; link.target = '_blank'; link.rel = 'noopener noreferrer'; link.textContent = label; details.append(link); }
    }
  }

  function compatibleProfiles() {
    return (state?.profiles || []).filter(profile => profile.material === els.spoolMaterial.value.trim().toUpperCase() && Number(profile.diameter_mm) === Number(els.spoolDiameter.value));
  }

  function renderPresetOptions(selected = els.spoolPreset.value) {
    if (!els.spoolPreset) return;
    const current = selected;
    els.spoolPreset.replaceChildren();
    const none = document.createElement('option'); none.value = ''; none.textContent = 'No preset mapped yet'; els.spoolPreset.append(none);
    for (const profile of compatibleProfiles()) { const option = document.createElement('option'); option.value = profile.name; option.textContent = profile.name; els.spoolPreset.append(option); }
    els.spoolPreset.value = compatibleProfiles().some(profile => profile.name === current) ? current : '';
    const profile = compatibleProfiles().find(item => item.name === els.spoolPreset.value);
    els.spoolProfileNote.textContent = profile ? `Preset information (not validated for this spool): ${profile.summary || ''} ${profile.note || ''}` : 'Only a known compatible preset can be mapped. Unmapped spools cannot be prepared.';
  }

  function renderManagedSpools() {
    if (!els.managedSpoolList) return;
    els.managedSpoolList.replaceChildren();
    for (const spool of state?.spools || []) {
      const row = document.createElement('div'); row.className = 'managed-spool-row';
      const info = document.createElement('span'); info.textContent = `${spool.name} · ${spool.material} · ${spool.archived ? 'Archived' : 'Active'}`;
      const actions = document.createElement('span'); actions.className = 'managed-spool-actions';
      if (!spool.archived) { const edit = document.createElement('button'); edit.type = 'button'; edit.className = 'text-button'; edit.textContent = 'Edit'; edit.addEventListener('click', () => openSpoolForm(spool)); actions.append(edit); }
      const archive = document.createElement('button'); archive.type = 'button'; archive.className = 'text-button'; archive.textContent = spool.archived ? 'Restore' : 'Archive'; archive.addEventListener('click', () => toggleArchive(spool)); actions.append(archive);
      row.append(info, actions); els.managedSpoolList.append(row);
    }
  }

  function openManager() { els.spoolManager.hidden = false; renderManagedSpools(); requestAnimationFrame(() => els.spoolManager.scrollIntoView({ behavior: 'smooth', block: 'nearest' })); }

  function openSpoolForm(spool = null) {
    openManager();
    if (!spool) createRequestId = null;
    els.spoolForm.hidden = false;
    els.spoolForm.reset();
    document.getElementById('spool-id').value = spool?.id || '';
    document.getElementById('spool-revision').value = spool?.revision ?? '';
    document.getElementById('spool-name').value = spool?.name || '';
    document.getElementById('spool-brand').value = spool?.brand || '';
    els.spoolMaterial.value = spool?.material || 'PLA';
    document.getElementById('spool-color').value = /^#[0-9a-f]{6}$/i.test(spool?.color || '') ? spool.color : '#e99a50';
    document.getElementById('spool-color-name').value = spool?.color_name || '';
    els.spoolDiameter.value = String(spool?.diameter_mm || 1.75);
    document.getElementById('spool-weight').value = spool?.nominal_weight_g || 1000;
    document.getElementById('spool-source').value = spool?.source_url || '';
    document.getElementById('spool-test').checked = spool ? Boolean(spool.test_record) : true;
    renderPresetOptions(spool?.preset_name || '');
    els.spoolFormMessage.textContent = '';
    document.getElementById('spool-name').focus();
  }

  async function toggleArchive(spool) {
    try {
      await api(`/api/spools/${encodeURIComponent(spool.id)}/archive`, { method: 'POST', body: JSON.stringify({ revision: spool.revision, archived: !spool.archived }) });
      state = await api('/api/state', { headers: { Accept: 'application/json' } });
      if (spool.archived && scannedSpoolId === spool.id) selectedSpoolId = spool.id;
      if (!spool.archived && document.getElementById('spool-id').value === spool.id) els.spoolForm.hidden = true;
      render(); showToast(spool.archived ? 'Spool restored.' : 'Spool archived.');
    } catch (error) { showToast(error.message); if (error.status === 409) { state = await api('/api/state'); render(); } }
  }

  function renderTargets() {
    const previousTargetId = els.targetSelect.value;
    els.targetSelect.replaceChildren();
    for (const target of state.targets || []) {
      const option = document.createElement('option');
      option.value = target.id;
      option.textContent = target.name;
      els.targetSelect.append(option);
    }
    const previousStillExists = state.targets?.some(target => target.id === previousTargetId);
    const firstWithProject = state.targets?.find(target => target.project);
    if (previousStillExists) els.targetSelect.value = previousTargetId;
    else if (firstWithProject) els.targetSelect.value = firstWithProject.id;
    else if (state.targets?.length) els.targetSelect.value = state.targets[0].id;
    renderProject();
  }

  function renderProject() {
    const target = currentTarget();
    const project = currentProject(target);
    els.projectState.replaceChildren();
    if (project) {
      const ready = document.createElement('div');
      ready.className = 'project-ready';
      const check = document.createElement('span');
      check.className = 'check';
      check.setAttribute('aria-hidden', 'true');
      check.textContent = '✓';
      const text = document.createElement('span');
      const strong = document.createElement('strong');
      strong.textContent = project.name;
      const meta = document.createElement('small');
      meta.textContent = `${safeText(project.printer_model, 'X2D')} · saved project ready`;
      text.append(strong, meta);
      ready.append(check, text);
      els.projectState.append(ready);
      els.uploadNote.textContent = isMacLocalPage ? 'Choose another saved project to register it to this target.' : 'Register a saved project from the Mac using its local page.';
    } else {
      const empty = document.createElement('div');
      empty.className = 'project-empty';
      empty.textContent = 'No project registered for this target yet.';
      els.projectState.append(empty);
      els.uploadNote.textContent = isMacLocalPage ? 'Choose a saved project file. It will be registered to the target above.' : 'Register a saved project from the Mac using its local page.';
    }
    renderSlots(project);
    document.getElementById('upload-row').hidden = !isMacLocalPage;
    updateReadyState();
  }

  function renderSlots(project) {
    const slots = Array.isArray(project?.slots) && project.slots.length ? project.slots : [{ name: 'Material 1' }];
    els.slotSelect.replaceChildren();
    const option = document.createElement('option');
    option.value = '0';
    option.textContent = typeof slots[0] === 'string' ? slots[0] : safeText(slots[0]?.name, 'Material 1');
    els.slotSelect.append(option);
    selectedSlot = 0;
    els.slotSelect.value = '0';
    els.slotWrap.hidden = true;
    const auxNote = document.getElementById('aux-slot-note');
    auxNote.hidden = slots.length < 2;
  }

  function renderSpools() {
    els.spoolList.replaceChildren();
    const spools = (state.spools || []).filter(spool => !spool.archived);
    if (!scanResolutionDone) {
      if (scannedSpoolId) {
        const selectedFromLink = spools.find(spool => spool.id === scannedSpoolId);
        selectedSpoolId = selectedFromLink?.id || null;
      } else {
        selectedSpoolId = spools[0]?.id || null;
      }
      scanResolutionDone = true;
    } else if (scannedSpoolId) {
      if (!spools.some(spool => spool.id === selectedSpoolId)) selectedSpoolId = null;
    } else if (!spools.some(spool => spool.id === selectedSpoolId)) {
      selectedSpoolId = spools[0]?.id || null;
    }

    if (scannedSpoolId && !spools.some(spool => spool.id === scannedSpoolId) && !selectedSpoolId) {
      const warning = document.createElement('p');
      warning.className = 'scan-warning';
      warning.setAttribute('role', 'alert');
      const archivedScan = state.spools?.some(spool => spool.id === scannedSpoolId && spool.archived);
      warning.textContent = archivedScan ? 'This scanned spool is archived. Restore it from Manage spools before using it.' : 'This label does not match a spool in the current local list. Choose an active spool below.';
      els.spoolList.append(warning);
    }

    if (!spools.length) {
      const empty = document.createElement('p');
      empty.className = 'project-empty';
      empty.textContent = 'No spools are available yet.';
      els.spoolList.append(empty);
    }

    for (const spool of spools) {
      const button = document.createElement('button');
      button.type = 'button';
      button.className = 'spool-option';
      button.setAttribute('aria-pressed', String(spool.id === selectedSpoolId));
      button.dataset.spoolId = spool.id;

      const swatch = document.createElement('span');
      swatch.className = 'spool-swatch';
      const colorKey = safeText(spool.color, '').toLowerCase();
      swatch.style.background = swatchColors[colorKey] || safeText(spool.color, '#dda05f');
      swatch.setAttribute('aria-hidden', 'true');

      const info = document.createElement('span');
      info.className = 'spool-info';
      const name = document.createElement('strong');
      name.textContent = spool.name;
      const meta = document.createElement('small');
      meta.textContent = `${safeText(spool.material, 'Filament')} · ${safeText(spool.preset_name, 'Preset not mapped')}`;
      info.append(name, meta);

      const tag = document.createElement('span');
      tag.className = 'spool-tag';
      tag.textContent = spool.test_record ? 'TEST' : 'SPOOL';
      const radio = document.createElement('span');
      radio.className = 'radio-mark';
      radio.setAttribute('aria-hidden', 'true');
      button.append(swatch, info, tag, radio);
      button.addEventListener('click', () => {
        selectedSpoolId = spool.id;
        renderSpools();
        renderJobs();
        updateReadyState();
      });
      els.spoolList.append(button);
    }
    const spool = getSpool();
    const details = document.getElementById('spool-details');
    details.replaceChildren();
    const archivedScan = scannedSpoolId ? state.spools?.find(item => item.id === scannedSpoolId && item.archived) : null;
    details.hidden = !spool && !archivedScan;
    if (archivedScan && !spool) {
      const heading = document.createElement('strong'); heading.textContent = `${archivedScan.name} · archived`;
      const message = document.createElement('p'); message.textContent = 'This scanned spool is archived, so it cannot be prepared.';
      const restore = document.createElement('button'); restore.type = 'button'; restore.className = 'button button-outline'; restore.textContent = 'Restore this spool'; restore.addEventListener('click', () => toggleArchive(archivedScan));
      details.append(heading, message, restore);
    } else if (spool) {
      renderSpoolDetails(spool, details);
    }
    els.editSpoolButton.disabled = !spool;
    els.spoolLabelLink.href = spool ? `/labels?spool_id=${encodeURIComponent(spool.id)}` : '/labels';
    renderManagedSpools();
    renderPresetOptions();
    els.selectionSummary.textContent = '';
    if (scannedSpoolId && !spools.some(item => item.id === scannedSpoolId) && !selectedSpoolId) {
      const archived = state.spools?.find(item => item.id === scannedSpoolId && item.archived);
      els.selectionSummary.textContent = archived ? `Scanned spool archived: ${archived.name}. Restore it to prepare a copy.` : 'Unrecognized spool link. Select an available spool below to continue.';
    } else if (scannedSpoolId && selectedSpoolId === scannedSpoolId) {
      els.selectionSummary.textContent = `Scanned spool selected: ${spool?.name || ''}. Choose the project target, then prepare a copy.`;
    } else if (spool) {
      els.selectionSummary.textContent = `${spool.name} · ${safeText(spool.preset_name, 'No preset mapped')}`;
    }
  }

  function updateReadyState() {
    const hasProject = Boolean(currentProject());
    const spool = getSpool();
    const archivedScan = !spool && state?.spools?.find(item => item.id === scannedSpoolId && item.archived);
    const hasPreset = Boolean(spool?.preset_name) && (state?.profiles || []).some(profile => profile.name === spool.preset_name && profile.material === String(spool.material).toUpperCase() && Number(profile.diameter_mm) === Number(spool.diameter_mm));
    const ready = hasProject && Boolean(spool) && hasPreset && !spool.archived;
    els.prepareButton.disabled = !ready;
    els.prepareNote.textContent = ready
      ? 'A new copy will be created from this saved project.'
      : !hasProject
        ? 'Register a saved project on this Mac to continue.'
        : spool?.archived || archivedScan ? 'Restore this archived spool before preparing.' : !spool?.preset_name ? 'Map a compatible preset to this spool before preparing.' : 'Choose a spool with a compatible preset to continue.';
  }

  function statusLabel(status) {
    if (status === 'confirmed') return ['User confirmed', 'confirmed'];
    if (status === 'open_requested') return ['Open requested · check Orca', ''];
    if (status === 'prepared') return ['Copy prepared', ''];
    return [safeText(status, 'Status unavailable'), 'error'];
  }

  function renderJobs() {
    const allJobs = [...(state.jobs || [])];
    const spool = getSpool();
    const target = currentTarget();
    const jobs = showAllJobs ? allJobs : allJobs.filter(job =>
      Boolean(spool && target) && job.spool_id === spool.id && job.target_id === target.id
    );
    els.jobsScope.textContent = showAllJobs
      ? `Showing all ${allJobs.length} handoff${allJobs.length === 1 ? '' : 's'}.`
      : `Showing handoffs for ${spool?.name || 'the selected spool'} on ${target?.name || 'the selected target'}.`;
    els.jobsHistoryToggle.textContent = showAllJobs ? 'Show selected spool and target' : 'Show all handoffs';
    els.jobsHistoryToggle.setAttribute('aria-pressed', String(showAllJobs));
    els.jobsCount.textContent = String(jobs.length);
    els.jobsList.replaceChildren();
    els.jobsEmpty.hidden = jobs.length > 0;
    els.jobsEmpty.querySelector('strong').textContent = showAllJobs ? 'Nothing prepared yet' : 'No handoffs for this selection';
    els.jobsEmpty.querySelector('p').textContent = showAllJobs
      ? 'Your updated project copies will appear here.'
      : !spool?.preset_name
        ? 'Use Edit selected to map a compatible preset, then prepare an updated copy.'
        : 'Prepare an updated copy above to create a handoff for this selection.';
    for (const job of jobs) {
      const card = document.createElement('article');
      card.className = 'job-card';
      const main = document.createElement('div');
      main.className = 'job-main';
      const icon = document.createElement('span');
      icon.className = 'job-icon';
      icon.setAttribute('aria-hidden', 'true');
      icon.textContent = '▧';
      const text = document.createElement('div');
      text.className = 'job-text';
      const title = document.createElement('strong');
      title.textContent = safeText(job.output_name, job.project_name || 'Prepared project copy');
      const spool = job.spool_snapshot || state.spools?.find(item => item.id === job.spool_id);
      const sub = document.createElement('small');
      sub.textContent = `${safeText(spool?.name, 'Selected spool')} · ${safeText(job.project_name, 'Project')}${job.profile_status ? ` · ${job.profile_status}` : ''}`;
      text.append(title, sub);
      main.append(icon, text);

      const actions = document.createElement('div');
      actions.className = 'job-actions';
      const [label, statusClass] = statusLabel(job.status);
      const status = document.createElement('span');
      status.className = `job-status ${statusClass}`.trim();
      status.textContent = label;
      if (job.error) status.title = job.error;
      actions.append(status);

      if (job.status === 'prepared') {
        const open = document.createElement('button');
        open.type = 'button';
        open.className = 'button button-dark job-button';
        open.textContent = 'Open in Orca';
        open.addEventListener('click', () => openJob(job.id, open));
        actions.append(open);
        const download = document.createElement('a');
        download.className = 'button button-outline job-button';
        download.href = `/api/jobs/${encodeURIComponent(job.id)}/download`;
        download.textContent = 'Download copy';
        actions.append(download);
      } else if (job.status === 'open_requested') {
        const retry = document.createElement('button');
        retry.type = 'button';
        retry.className = 'button button-dark job-button';
        retry.textContent = 'Open project again';
        retry.addEventListener('click', () => openJob(job.id, retry, true));
        actions.append(retry);
        const confirm = document.createElement('button');
        confirm.type = 'button';
        confirm.className = 'button button-outline job-button';
        confirm.textContent = 'I opened it';
        confirm.addEventListener('click', () => confirmJob(job.id, confirm));
        actions.append(confirm);
        const download = document.createElement('a');
        download.className = 'button button-outline job-button';
        download.href = `/api/jobs/${encodeURIComponent(job.id)}/download`;
        download.textContent = 'Download copy';
        actions.append(download);
      } else if (job.status === 'confirmed') {
        const download = document.createElement('a');
        download.className = 'button button-outline job-button';
        download.href = `/api/jobs/${encodeURIComponent(job.id)}/download`;
        download.textContent = 'Download copy';
        actions.append(download);
      }
      card.append(main, actions);
      if (job.status === 'open_requested') {
        const note = document.createElement('p');
        note.className = 'job-handoff-note';
        note.textContent = 'Check that Orca’s title matches this filename. If Orca restores an older project, finish the recovery prompt and choose Open project again. Confirm only after checking the material.';
        card.append(note);
      }
      els.jobsList.append(card);
    }
  }


  function updateNetworkAddress() {
    const lanLink = document.getElementById('lan-link');
    if (state?.lan_url) {
      lanLink.href = state.lan_url;
      lanLink.textContent = state.lan_url;
      lanLink.hidden = false;
    } else {
      lanLink.hidden = true;
    }
    document.getElementById('phone-address').hidden = !state?.lan_url || !isMacLocalPage;
    document.body.classList.toggle('phone-client', !isMacLocalPage);
    document.getElementById('loopback-note').hidden = !isMacLocalPage || !state?.lan_url;
  }

  function render() {
    renderTargets();
    renderSpools();
    renderJobs();
    updateNetworkAddress();
    updateReadyState();
  }

  async function refreshState() {
    els.loadingState.hidden = false;
    els.workspace.hidden = true;
    els.pairPanel.hidden = true;
    els.errorState.hidden = true;
    try {
      state = await api('/api/state', { headers: { Accept: 'application/json' } });
      updateNetworkAddress();
      els.loadingState.hidden = true;
      if (!state.authenticated) {
        els.pairPanel.hidden = false;
        return;
      }
      els.workspace.hidden = false;
      render();
    } catch (error) {
      els.loadingState.hidden = true;
      els.errorState.hidden = false;
      els.errorCopy.textContent = error.message.includes('Failed to fetch')
        ? 'Make sure the local AutoFilament service is running, then refresh this page.'
        : error.message;
    }
  }

  els.targetSelect.addEventListener('change', () => {
    selectedSlot = 0;
    renderProject();
    renderJobs();
    updateReadyState();
  });
  els.jobsHistoryToggle.addEventListener('click', () => { showAllJobs = !showAllJobs; renderJobs(); });
  document.getElementById('add-spool-button').addEventListener('click', () => openSpoolForm());
  els.editSpoolButton.addEventListener('click', () => { const spool = getSpool(); if (spool) openSpoolForm(spool); });
  document.getElementById('close-manager-button').addEventListener('click', () => { els.spoolManager.hidden = true; });
  document.getElementById('cancel-spool-button').addEventListener('click', () => { els.spoolForm.reset(); els.spoolForm.hidden = true; els.spoolFormMessage.textContent = ''; createRequestId = null; });
  els.spoolMaterial.addEventListener('input', () => renderPresetOptions(''));
  els.spoolDiameter.addEventListener('change', () => renderPresetOptions(''));
  els.spoolPreset.addEventListener('change', () => renderPresetOptions(els.spoolPreset.value));
  els.spoolForm.addEventListener('submit', async event => {
    event.preventDefault();
    const id = document.getElementById('spool-id').value;
    const material = els.spoolMaterial.value.trim();
    const payload = {
      name: document.getElementById('spool-name').value.trim(), brand: document.getElementById('spool-brand').value.trim(),
      material, color: document.getElementById('spool-color').value, color_name: document.getElementById('spool-color-name').value.trim(),
      diameter_mm: Number(els.spoolDiameter.value), nominal_weight_g: Number(document.getElementById('spool-weight').value),
      source_url: document.getElementById('spool-source').value.trim(), preset_name: els.spoolPreset.value || null,
      test_record: document.getElementById('spool-test').checked
    };
    if (!id && !createRequestId) createRequestId = randomId();
    const button = document.getElementById('save-spool-button'); button.disabled = true;
    els.spoolFormMessage.textContent = 'Saving spool…';
    try {
      const result = await api(id ? `/api/spools/${encodeURIComponent(id)}` : '/api/spools', { method: 'POST', body: JSON.stringify(id ? { ...payload, revision: Number(document.getElementById('spool-revision').value) } : { ...payload, request_id: createRequestId }) });
      const saved = result.spool;
      // Keep the committed identity if refreshing the record list fails.
      document.getElementById('spool-id').value = saved.id;
      document.getElementById('spool-revision').value = saved.revision;
      if (!id) createRequestId = null;
      state = await api('/api/state', { headers: { Accept: 'application/json' } });
      selectedSpoolId = saved.id; scanResolutionDone = true; render();
      els.spoolFormMessage.textContent = 'Saved. You can make further edits or close this panel.';
      showToast('Spool saved.');
    } catch (error) {
      if (error.status === 409 && !id) {
        els.spoolFormMessage.textContent = 'A previous save used this request. Your entries remain here; check the record list for that save and open it to edit.';
      } else {
        els.spoolFormMessage.textContent = error.status === 409 ? 'This spool changed elsewhere. Your form is unchanged; review the current record in the list, then reopen it to edit.' : error.message;
      }
      if (error.status === 409) { state = await api('/api/state'); render(); }
    } finally { button.disabled = false; }
  });
  els.slotSelect.addEventListener('change', () => {
    selectedSlot = Number(els.slotSelect.value) || 0;
  });

  els.pairForm.addEventListener('submit', async event => {
    event.preventDefault();
    const button = els.pairForm.querySelector('button[type="submit"]');
    button.disabled = true;
    setMessage(els.pairMessage, 'Connecting…');
    try {
      await api('/api/pair', { method: 'POST', body: JSON.stringify({ code: els.pairCode.value.trim() }) });
      setMessage(els.pairMessage, 'Connected to your Mac.', true);
      await refreshState();
    } catch (error) {
      setMessage(els.pairMessage, error.message);
    } finally {
      button.disabled = false;
    }
  });

  els.projectFile.addEventListener('change', async () => {
    const file = els.projectFile.files?.[0];
    if (!file) return;
    const target = currentTarget();
    if (!target) {
      setMessage(els.uploadMessage, 'Choose a printer target first.');
      return;
    }
    const button = document.querySelector('.upload-button');
    button.setAttribute('aria-busy', 'true');
    button.classList.add('is-busy');
    setMessage(els.uploadMessage, `Registering ${file.name}…`);
    try {
      const query = new URLSearchParams({ target_id: target.id, name: file.name });
      const data = await api(`/api/projects?${query}`, { method: 'POST', body: await file.arrayBuffer(), headers: { 'Content-Type': 'application/octet-stream' } });
      if (data?.state) state = data.state;
      else if (data?.targets) state = data;
      else state = await api('/api/state', { headers: { Accept: 'application/json' } });
      render();
      setMessage(els.uploadMessage, `${file.name} registered to ${target.name}.`, true);
      showToast('Saved project registered on this Mac.');
    } catch (error) {
      setMessage(els.uploadMessage, error.message);
    } finally {
      button.removeAttribute('aria-busy');
      button.classList.remove('is-busy');
      els.projectFile.value = '';
    }
  });

  els.prepareButton.addEventListener('click', async () => {
    const spool = getSpool();
    const target = currentTarget();
    const project = currentProject(target);
    if (!spool || !target || !project) return;
    els.prepareButton.disabled = true;
    setMessage(els.prepareMessage, 'Preparing a fresh project copy…');
    const requestKey = [spool.id, spool.revision, target.id, project.id, project.sha256, selectedSlot].join(':');
    if (!prepareRequestIds.has(requestKey)) prepareRequestIds.set(requestKey, randomId());
    try {
      const data = await api('/api/prepare', {
        method: 'POST',
        body: JSON.stringify({ spool_id: spool.id, spool_revision: spool.revision, target_id: target.id, project_id: project.id, project_sha256: project.sha256, slot: selectedSlot, request_id: prepareRequestIds.get(requestKey) })
      });
      if (data?.state) state = data.state;
      else if (data?.targets) state = data;
      else state = await api('/api/state', { headers: { Accept: 'application/json' } });
      render();
      setMessage(els.prepareMessage, 'Copy prepared. Choose Open in Orca when you’re ready.', true);
      showToast('Your updated copy is ready.');
      document.getElementById('jobs-title').scrollIntoView({ behavior: 'smooth', block: 'center' });
    } catch (error) {
      setMessage(els.prepareMessage, error.message);
      updateReadyState();
    }
  });

  async function openJob(id, button, retry = false) {
    button.disabled = true;
    button.textContent = 'Requesting…';
    try {
      const data = await api(`/api/jobs/${encodeURIComponent(id)}/open`, { method: 'POST', body: JSON.stringify({ retry }) });
      if (data?.state) state = data.state;
      else if (data?.jobs) state = data;
      else state = await api('/api/state', { headers: { Accept: 'application/json' } });
      render();
      showToast('Open requested. Check the new project title and material in Orca.');
    } catch (error) {
      button.disabled = false;
      button.textContent = retry ? 'Open project again' : 'Open in Orca';
      showToast(error.message);
    }
  }

  async function confirmJob(id, button) {
    button.disabled = true;
    button.textContent = 'Saving…';
    try {
      const data = await api(`/api/jobs/${encodeURIComponent(id)}/confirm`, { method: 'POST', body: JSON.stringify({}) });
      if (data?.state) state = data.state;
      else if (data?.jobs) state = data;
      else state = await api('/api/state', { headers: { Accept: 'application/json' } });
      render();
      showToast('Your confirmation was recorded.');
    } catch (error) {
      button.disabled = false;
      button.textContent = 'I opened it';
      showToast(error.message);
    }
  }

  els.retryButton.addEventListener('click', refreshState);
  refreshState();
})();
