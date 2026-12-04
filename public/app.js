function setUpExampleTabs(controls) {
  const tabs = Array.from(controls.querySelectorAll('button'));
  const panels = tabs.map(tab => document.getElementById(tab.getAttribute('aria-controls')));

  function showExample(index) {
    tabs.forEach((tab, position) => {
      const selected = position === index;
      tab.setAttribute('aria-selected', String(selected));
      tab.tabIndex = selected ? 0 : -1;
      panels[position].hidden = !selected;
    });
  }

  controls.setAttribute('role', 'tablist');
  tabs.forEach((tab, index) => {
    tab.setAttribute('role', 'tab');
    panels[index].setAttribute('role', 'tabpanel');
    panels[index].setAttribute('aria-labelledby', tab.id);
    panels[index].tabIndex = 0;
    tab.addEventListener('click', () => showExample(index));
    tab.addEventListener('keydown', (event) => {
      const last = tabs.length - 1;
      const next = {
        ArrowLeft: index === 0 ? last : index - 1,
        ArrowRight: index === last ? 0 : index + 1,
        Home: 0,
        End: last,
      };
      if (!Object.hasOwn(next, event.key)) return;
      event.preventDefault();
      showExample(next[event.key]);
      tabs[next[event.key]].focus();
    });
  });
  showExample(0);
  controls.hidden = false;
}

document.querySelectorAll('.flow-tabs, .sample-controls').forEach(setUpExampleTabs);

function briefPrompt(title) {
  let question = 'What would you like to achieve, and when?';
  if (/pentest|penetration test|retest/i.test(title)) {
    question = 'What needs testing, and when do you need the report?';
  } else if (/IAM|identity|access|MFA|SSO/i.test(title)) {
    question = 'Which systems or access decisions do you need help with?';
  } else if (/ISO 27001|certification body/i.test(title)) {
    question = 'Where are you in the audit process, and what help do you need?';
  } else if (/questionnaire/i.test(title)) {
    question = 'What is your customer asking for, and when is it due?';
  }
  return question;
}

function setUpProjectRequest() {
  const form = document.querySelector('#project-form');
  if (!form) return;

  const service = form.elements.namedItem('service');
  const status = form.querySelector('#status');
  const submit = form.querySelector('button[type="submit"]');
  const scopeFields = Array.from(form.querySelectorAll('[data-brief-label]'));
  const briefLabel = scopeFields.length === 0 ? form.querySelector('label[for="brief"]') : null;
  const reviewPreview = 'reviewPreview' in document.body.dataset;

  function updateBriefPrompt() {
    if (briefLabel) briefLabel.textContent = briefPrompt(service.value);
  }

  function hasService(value) {
    return service.options && Array.from(service.options).some(option => option.value === value);
  }

  const requested = new URLSearchParams(location.search).get('service');
  if (requested && hasService(requested)) service.value = requested;

  if (briefLabel) {
    service.addEventListener('change', updateBriefPrompt);
    updateBriefPrompt();

    document.addEventListener('click', (event) => {
      const requestLink = event.target.closest('a[data-service]');
      if (!requestLink || event.defaultPrevented || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;

      const selected = requestLink.dataset.service;
      if (!hasService(selected)) return;

      event.preventDefault();
      location.hash = 'request';
      service.value = selected;
      updateBriefPrompt();
      service.focus({ preventScroll: true });
    });
  }

  form.addEventListener('submit', async (event) => {
    event.preventDefault();
    const project = service.value;
    const application = project === 'Provider application';
    status.removeAttribute('data-confirmed');
    if (reviewPreview) {
      status.textContent = application
        ? 'Application demo complete. For a live application, Cyber Connect reviews your experience and emails you if more details are needed. This demo sends and saves nothing.'
        : 'Demo complete for ' + project + '. For a live request, Cyber Connect reviews your brief and follows up by email. This demo sends and saves nothing.';
      status.focus();
      return;
    }

    submit.disabled = true;
    status.textContent = application ? 'Sending your application…' : 'Sending your request…';

    try {
      const fields = new FormData(form);
      const lines = scopeFields.flatMap(field => {
        const answer = fields.get(field.name)?.trim();
        return answer ? [field.dataset.briefLabel + ': ' + answer] : [];
      });
      const notes = fields.get('brief')?.trim();
      if (notes) lines.push(notes);

      const response = await fetch(form.action, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          service: project,
          email: fields.get('email'),
          brief: lines.join('\n'),
        }),
      });
      const result = await response.json();
      if (!response.ok) {
        status.textContent = result.error || 'Your request could not be sent. Please try again.';
        return;
      }
      form.reset();
      history.replaceState(null, '', location.pathname + (application ? '#apply' : '#request'));
      updateBriefPrompt();
      status.setAttribute('data-confirmed', '');
      const received = application ? 'Application received.' : 'Brief received for ' + project + '.';
      status.textContent = received + ' Keep your reference ' + result.reference + '. This preview saves your submission locally and sends no email.';
    } catch {
      status.textContent = 'We could not confirm receipt. Check your connection before trying again.';
    } finally {
      submit.disabled = false;
      status.focus();
    }
  });
}

setUpProjectRequest();

function enableCatalogSearch() {
  const search = document.querySelector('#project-search');
  if (!search) return;
  const clear = document.querySelector('#clear-project-search');
  const feedback = document.querySelector('#project-search-status');
  const normalize = (text) => text.toLowerCase().replace(/[-/]/g, ' ');
  const groups = Array.from(document.querySelectorAll('#project-catalog details'), (section) => {
    const category = section.querySelector('summary').textContent;
    const projects = Array.from(section.querySelectorAll('article'), (article) => ({
      article,
      searchText: normalize(category + ' ' + article.querySelector('h3').textContent
        + ' ' + article.querySelector('p').textContent),
    }));
    return { section, projects };
  });
  let openBeforeSearch = null;

  function filterProjects() {
    const terms = normalize(search.value).trim().split(/\s+/).filter(Boolean);
    clear.disabled = search.value.length === 0;
    if (terms.length === 0) {
      if (openBeforeSearch) {
        groups.forEach(({ section, projects }, index) => {
          section.hidden = false;
          section.open = openBeforeSearch[index];
          projects.forEach(({ article }) => { article.hidden = false; });
        });
        openBeforeSearch = null;
      }
      feedback.textContent = '';
      return;
    }

    if (!openBeforeSearch) openBeforeSearch = groups.map(({ section }) => section.open);
    let total = 0;
    for (const { section, projects } of groups) {
      let matches = 0;
      for (const { article, searchText } of projects) {
        const found = terms.every((term) => searchText.includes(term));
        article.hidden = !found;
        if (found) matches += 1;
      }
      section.hidden = matches === 0;
      section.open = matches > 0;
      total += matches;
    }

    feedback.textContent = total === 0
      ? 'No projects found. Try another term.'
      : total === 1 ? '1 project found.' : total + ' projects found.';
  }

  search.addEventListener('input', filterProjects);
  clear.addEventListener('click', () => {
    search.value = '';
    filterProjects();
    search.focus();
  });

  function openOutcome(hash) {
    const match = groups.find(({ section }) => section.id && '#' + section.id === hash);
    if (!match) return;
    if (search.value) {
      search.value = '';
      filterProjects();
    }
    match.section.open = true;
    return match.section;
  }

  document.querySelectorAll('.project-outcomes a').forEach(link => {
    link.addEventListener('click', (event) => {
      if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      openOutcome(link.hash)?.querySelector('summary').focus({ preventScroll: true });
    });
  });
  window.addEventListener('hashchange', () => openOutcome(location.hash));
  filterProjects();
  openOutcome(location.hash);
  document.querySelector('#catalog-search').hidden = false;
}

enableCatalogSearch();

function enableVendorDirectory() {
  const form = document.querySelector('#vendor-filters');
  if (!form) return;

  document.querySelectorAll('.vendor-mark img').forEach(img => {
    const useInitial = () => {
      if (!img.isConnected) return;
      const name = img.closest('.vendor-entry')?.querySelector('h3')?.textContent || '';
      const initial = document.createElement('span');
      initial.setAttribute('aria-hidden', 'true');
      initial.textContent = name.trim().charAt(0).toUpperCase() || '?';
      img.replaceWith(initial);
    };
    const checkSize = () => {
      if (img.naturalWidth > 0 && img.naturalWidth < 40) useInitial();
    };
    if (img.complete) {
      if (img.naturalWidth === 0) useInitial();
      else checkSize();
    } else {
      img.addEventListener('error', useInitial);
      img.addEventListener('load', checkSize);
    }
  });

  const search = form.elements.namedItem('q');
  const facets = ['kind', 'category', 'region'].map(name => form.elements.namedItem(name));
  const category = form.elements.namedItem('category');
  const count = document.querySelector('#vendor-count');
  const empty = document.querySelector('#vendor-empty');
  const reset = form.querySelector('button[type="reset"]');
  const more = document.querySelector('#vendor-more');
  const shortcuts = document.querySelector('#vendor-shortcuts');
  const chips = shortcuts ? Array.from(shortcuts.querySelectorAll('button[data-category]')) : [];
  const pageSize = 24;
  let visibleLimit = pageSize;
  const normalize = value => value.toLocaleLowerCase('en').normalize('NFD').replace(/\p{M}/gu, '');
  const vendors = Array.from(document.querySelectorAll('#vendor-list > li'), entry => ({
    entry,
    text: normalize([entry.querySelector('.vendor-entry-main').textContent,
      entry.dataset.regionLabel].join(' ')),
  }));

  function syncChips() {
    for (const chip of chips) {
      chip.setAttribute('aria-pressed', String(chip.dataset.category === category.value));
    }
  }

  function readFacets() {
    const params = new URLSearchParams(location.search);
    for (const facet of facets) {
      const value = params.get(facet.name);
      facet.value = Array.from(facet.options).some(option => option.value === value) ? value : '';
    }
  }

  function applyFilters() {
    const query = normalize(search.value).trim();
    const terms = query ? query.split(/\s+/) : [];
    const active = facets.filter(facet => facet.value);
    let total = 0;
    for (const { entry, text } of vendors) {
      const match = active.every(facet => entry.dataset[facet.name].split(' ').includes(facet.value))
        && terms.every(term => text.includes(term));
      if (match) total += 1;
      entry.hidden = !match || total > visibleLimit;
    }
    count.textContent = total > visibleLimit ? `Showing ${visibleLimit} of ${total} listings`
      : total === 1 ? '1 listing' : total + ' listings';
    more.hidden = total <= visibleLimit;
    empty.hidden = total !== 0;
    reset.disabled = !query && active.length === 0;
  }

  function updateFacetUrl() {
    const url = new URL(location.href);
    for (const facet of facets) {
      if (facet.value) url.searchParams.set(facet.name, facet.value);
      else url.searchParams.delete(facet.name);
    }
    history.replaceState(null, '', url);
  }

  function resetResults() {
    visibleLimit = pageSize;
    applyFilters();
  }

  more.addEventListener('click', () => {
    const firstNewIndex = visibleLimit;
    visibleLimit += pageSize;
    applyFilters();
    const heading = document.querySelectorAll('#vendor-list > li:not([hidden]) h3')[firstNewIndex];
    if (heading) {
      heading.tabIndex = -1;
      heading.focus();
    }
  });
  search.addEventListener('input', resetResults);
  form.addEventListener('change', event => {
    if (!facets.includes(event.target)) return;
    resetResults();
    updateFacetUrl();
    syncChips();
  });
  chips.forEach(chip => {
    chip.addEventListener('click', () => {
      category.value = chip.dataset.category;
      resetResults();
      updateFacetUrl();
      syncChips();
    });
  });
  form.addEventListener('submit', event => event.preventDefault());
  form.addEventListener('reset', event => {
    event.preventDefault();
    search.value = '';
    facets.forEach(facet => { facet.value = ''; });
    resetResults();
    updateFacetUrl();
    syncChips();
    search.focus();
  });
  window.addEventListener('popstate', () => {
    readFacets();
    resetResults();
    syncChips();
  });
  readFacets();
  applyFilters();
  syncChips();
  form.hidden = false;
  if (shortcuts) shortcuts.hidden = false;
}

enableVendorDirectory();
