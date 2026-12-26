// Let the reader choose how alerts are measured, and compare the answer with the truth.
//
// What it does: draws the map and looks up numbers that Python calculated before.
// Who calls it: docs/index.html; tests/test_docs.py runs `answer` with Node when it is installed.
// What it returns: nothing on the page; `answer` returns the numbers of one choice.
//
//   controls -> answer(data, choice) -> numbers, bars, words, table
//                                 \
//                                  +-> which alerts are orange or grey on the map

// The page says its language; Node has no page and gets English.
const portuguese = typeof document !== "undefined" && document.documentElement.lang === "pt-BR";
// Both sentences stand side by side, so nobody changes one and forgets the other.
const say = (english, brazilian) => (portuguese ? brazilian : english);
// Thousands and decimals follow the language of the page.
const number = (value, digits = 0) => value.toLocaleString(portuguese ? "pt-BR" : "en-GB", { minimumFractionDigits: digits, maximumFractionDigits: digits });
// Names of the choices in Portuguese, in the order of the Python table.
const PROJECTIONS = ["Área equivalente (Albers do Brasil)", "UTM fuso 22", "UTM fuso 23", "Web Mercator", "Graus quadrados"];
// The three ways to add alerts, in the order of the Python table.
const RULES = ["Unir e depois cortar na divisa", "Somar todos os alertas", "Alerta inteiro para cada município"];

// Only looks up the table, so the browser cannot disagree with Python.
function answer(data, choice) {
  // Hectares of each municipality for these four choices.
  const places = data.table[choice.projection][choice.rule][choice.minimum][choice.day];
  // The same day and the reference: equal area, joined, 3 hectares.
  const reference = data.table[0][0][data.minimums.indexOf(3)][choice.day];
  // Missed and false ground depend only on the day and the minimum.
  const [missed, invented] = data.errors[choice.minimum][choice.day];
  // The report is the sum of its table, as a reader would add it.
  const reported = places.reduce((sum, hectares) => sum + hectares, 0);
  // One object with everything that the page shows.
  return { places, reference, missed, invented, reported, truth: data.truth_ha[choice.day] };
}

// Explains the number in words, because a number alone hides its cause.
function words(result, choice) {
  // Zero truth would divide by zero.
  const percent = (100 * (result.reported - result.truth)) / Math.max(1, result.truth);
  // The start of the text states the two errors that a total hides.
  const start = say(
    // English, with the numbers of this choice.
    `${result.missed} ha of real clearing are missing, and ${result.invented} ha were never cleared. `,
    // The same sentence in Portuguese.
    `Faltam ${result.missed} ha de desmatamento real, e ${result.invented} ha nunca foram desmatados. `,
  );
  // Adding every alert is the largest mistake, so it is explained first.
  if (choice.rule === 1) return start + say("On top of that, ground seen by both satellites, or in two passes, counts more than once.", "Além disso, a área vista pelos dois satélites, ou em duas passagens, conta mais de uma vez.");
  // The second rule gives border alerts to both sides.
  if (choice.rule === 2) return start + say("On top of that, a clearing on a border is given in full to each side.", "Além disso, uma clareira na divisa vai inteira para cada lado.");
  // A small difference with two large errors is the trap of this case.
  if (Math.abs(percent) < 3 && result.missed + result.invented > 0.08 * result.truth) return start + say("The total looks right only because the two errors cancel each other.", "O total parece certo só porque os dois erros se cancelam.");
  // A bent map changes every hectare by the same share.
  if (choice.projection > 0) return start + say("The map adds its own error to every hectare.", "O mapa soma o próprio erro a cada hectare.");
  // The normal case.
  return start + say("A total cannot show these two errors; only a comparison with the ground can.", "O total não mostra esses dois erros; só a comparação com o terreno mostra.");
}

// Node loads this file for a test and has no page, so drawing starts only in a browser.
if (typeof document !== "undefined") {
  // Everything stays in one function, so the names do not meet other scripts.
  (() => {
    // The data was written into the page, because a file opened from the disk cannot load another file.
    const data = JSON.parse(document.getElementById("world-data").textContent);
    // Short access to the elements of the simulator.
    const find = (name) => document.getElementById(`s-${name}`);
    // SVG elements need their own namespace.
    const draw = (name, parent, attributes) => {
      // An element made without the namespace would stay invisible.
      const element = document.createElementNS("http://www.w3.org/2000/svg", name);
      // Copy all attributes.
      for (const [key, value] of Object.entries(attributes)) element.setAttribute(key, value);
      // Without a parent the element would not be on the page.
      parent.append(element);
      // The caller may change it later.
      return element;
    };
    // The full size of the map, in units of ten metres.
    const [width, height] = data.map.size;
    // The map element.
    const map = find("map");
    // The part of the map that is visible now.
    const view = { x: 0, y: 0, size: 1 };

    // Fills a list with the choices that Python measured.
    const fill = (name, texts) => texts.forEach((text, index) => find(name).add(new Option(text, index)));
    // Maps, in the order of the table.
    fill("projection", data.projections.map((name, index) => say(name, PROJECTIONS[index])));
    // Rules, in the order of the table.
    fill("rule", data.rules.map((name, index) => say(name, RULES[index])));
    // Minimum sizes with their unit.
    fill("minimum", data.minimums.map((size) => (size ? say(`${size} ha or more`, `${String(size).replace(".", ",")} ha ou mais`) : say("every alert, however small", "todo alerta, por menor que seja"))));
    // The slider moves over the list of cut-off dates.
    find("day").max = data.days.length - 1;

    // Water lies under everything else.
    draw("path", map, { d: data.map.river, fill: "#1d5f80" });
    // Roads explain why clearings form lines.
    draw("path", map, { d: data.map.roads, fill: "#8a7a63" });
    // Properties and reserves can be hidden together.
    const land = draw("g", map, { stroke: "#a7b8ae", "stroke-width": 3, fill: "none" });
    // The outline of each property.
    for (const d of data.map.properties) draw("path", land, { d });
    // The reserve is a light green surface.
    for (const d of data.map.reserves) draw("path", land, { d, fill: "#4ade80", "fill-opacity": 0.12, stroke: "none" });
    // One path for each alert, with its day and its size.
    const alerts = data.map.alerts.map(([day, hectares, d]) => ({ day, hectares, path: draw("path", map, { d, "fill-opacity": 0.55 }) }));
    // The truth is a line over the alerts, so both stay visible.
    const cuts = data.map.truth.map(([day, d]) => ({ day, path: draw("path", map, { d, fill: "none", stroke: "#6ee7b7", "stroke-width": 5 }) }));
    // Borders come last, because they decide who gets the hectares.
    for (const d of data.map.municipalities) draw("path", map, { d, fill: "none", stroke: "#ffffff", "stroke-width": 6, "stroke-dasharray": "22 14" });

    // Shows the visible part and keeps it inside the map.
    const look = () => {
      // The view cannot leave the right side.
      view.x = Math.min(Math.max(0, view.x), width * (1 - view.size));
      // The same for the lower side.
      view.y = Math.min(Math.max(0, view.y), height * (1 - view.size));
      // The browser does the scaling.
      map.setAttribute("viewBox", `${view.x} ${view.y} ${width * view.size} ${height * view.size}`);
    };
    // Changes the size around the centre of the view.
    const zoom = (factor) => {
      // Never larger than the map, never closer than one eighth.
      const size = Math.min(1, Math.max(0.125, view.size * factor));
      // The centre stays where it is.
      view.x += (width * (view.size - size)) / 2;
      // The same for the vertical axis.
      view.y += (height * (view.size - size)) / 2;
      // Keep the new size.
      view.size = size;
      // The new view must reach the screen.
      look();
    };
    // Moves the view by a share of its own size.
    const move = (right, down) => {
      // A close view moves in small steps.
      view.x += right * width * view.size * 0.2;
      // The same for the vertical axis.
      view.y += down * height * view.size * 0.2;
      // The new view must reach the screen.
      look();
    };

    // Reads the controls, looks up the answer and shows it.
    const show = () => {
      // Positions in the table.
      const choice = { projection: +find("projection").value, rule: +find("rule").value, minimum: +find("minimum").value, day: +find("day").value };
      // The numbers of Python for this choice.
      const result = answer(data, choice);
      // The day number and the date of the cut-off.
      const [day, iso] = data.days[choice.day];
      // Noon avoids a change of day in other time zones.
      const date = new Date(`${iso}T12:00:00`).toLocaleDateString(portuguese ? "pt-BR" : "en-GB", { day: "numeric", month: "long", year: "numeric" });
      // The smallest alert that counts.
      const minimum = data.minimums[choice.minimum];
      // A date is easier to understand than a day number.
      find("date").textContent = date;
      // Screen readers need the date too, not the position of the slider.
      find("day").setAttribute("aria-valuetext", date);
      // The number that would be published.
      find("reported").textContent = `${number(result.reported)} ha`;
      // The number that nobody has in real life.
      find("truth").textContent = `${number(result.truth)} ha`;
      // The sign matters, so a plus is written.
      const gap = result.reported - result.truth;
      // Hectares and percent together.
      find("difference").textContent = `${gap > 0 ? "+" : ""}${number(gap)} ha (${gap > 0 ? "+" : ""}${number((100 * gap) / Math.max(1, result.truth), 1)}%)`;
      // The cause of the difference.
      find("words").textContent = words(result, choice);
      // Old bars are removed first.
      find("bars").replaceChildren();
      // Four bars with one scale.
      const bars = [
        // The published number has the colour of the alerts on the map.
        [say("Reported", "Relatado"), result.reported, "#fb923c"],
        // The truth has the colour of its outline.
        [say("Really cleared", "Desmatado"), result.truth, "#6ee7b7"],
        // Red stands for a loss in all figures.
        [say("Missed", "Faltou"), result.missed, "#f87171"],
        // Violet stands for false ground in all figures.
        [say("Never cleared", "Nunca houve"), result.invented, "#c084fc"],
      ];
      // The longest possible bar for this day keeps the scale honest.
      const longest = Math.max(...bars.map(([, hectares]) => hectares), 1);
      // One line for each bar.
      bars.forEach(([name, hectares, colour], index) => {
        // Name on the left.
        draw("text", find("bars"), { x: 0, y: 24 + index * 36, fill: "#b9c3ca", "font-size": 14 }).textContent = name;
        // Length by hectares.
        draw("rect", find("bars"), { x: 105, y: 10 + index * 36, width: Math.max(2, (150 * hectares) / longest), height: 20, rx: 4, fill: colour });
        // The number at the end of the bar.
        draw("text", find("bars"), { x: 112 + Math.max(2, (150 * hectares) / longest), y: 25 + index * 36, fill: "#f2f4f3", "font-size": 14 }).textContent = number(hectares);
      });
      // Every alert gets its colour or is hidden.
      for (const alert of alerts) {
        // Alerts from later days do not exist yet for this reader.
        alert.path.style.display = alert.day <= day && find("show-alerts").checked ? "" : "none";
        // Grey alerts are seen but not counted.
        alert.path.setAttribute("fill", alert.hectares >= minimum ? "#fb923c" : "#9ca3af");
      }
      // Real cuts appear on the day of the cut, before any alert.
      for (const cut of cuts) cut.path.style.display = cut.day <= day && find("show-truth").checked ? "" : "none";
      // Properties are a choice of the reader.
      land.style.display = find("show-properties").checked ? "" : "none";
      // The table shows who wins and who loses hectares.
      find("rows").replaceChildren(
        // One row for each municipality.
        ...result.places.map((hectares, index) => {
          // A new table row.
          const row = document.createElement("tr");
          // Text cells, so no value can become markup.
          for (const text of [`M${index + 1}`, number(hectares), number(result.reference[index])]) row.insertCell().textContent = text;
          // The finished row.
          return row;
        }),
      );
    };
    // Puts the four choices in the controls.
    const choose = (projection, rule, minimum, day) => {
      // Lists are chosen by their position.
      find("projection").value = projection;
      // Rules use positions as well.
      find("rule").value = rule;
      // The minimum, by its size and not by its position.
      find("minimum").value = data.minimums.indexOf(minimum);
      // The cut-off date.
      find("day").value = day;
      // Show the new answer.
      show();
    };

    // Any change of a control gives a new answer.
    for (const name of ["day", "minimum", "rule", "projection", "show-truth", "show-alerts", "show-properties"]) find(name).addEventListener("input", show);
    // At 7 hectares the total is almost perfect for the wrong reason.
    find("trap").addEventListener("click", () => choose(0, 0, 7, data.days.length - 1));
    // Back to the rules of this project.
    find("reset").addEventListener("click", () => choose(0, 0, 3, data.days.length - 1));
    // Less ground, more detail.
    find("in").addEventListener("click", () => zoom(0.6));
    // The exact opposite of zooming in.
    find("out").addEventListener("click", () => zoom(1 / 0.6));
    // The keyboard does the same as the buttons.
    map.addEventListener("keydown", (event) => {
      // One action for each key.
      const action = { ArrowLeft: () => move(-1, 0), ArrowRight: () => move(1, 0), ArrowUp: () => move(0, -1), ArrowDown: () => move(0, 1), "+": () => zoom(0.6), "=": () => zoom(0.6), "-": () => zoom(1 / 0.6) }[event.key];
      // Other keys keep their normal job, so nobody is trapped in the map.
      if (!action) return;
      // The page must not scroll at the same time.
      event.preventDefault();
      // Move or zoom.
      action();
    });
    // The whole map first.
    look();
    // Start with the rules of this project.
    choose(0, 0, 3, data.days.length - 1);
  })();
}
