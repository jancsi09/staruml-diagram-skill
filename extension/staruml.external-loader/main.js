const fs = require("fs");

function init() {
  app.commands.register("external-loader:import", async function (fullPath) {
    let filePath = fullPath;
    if (!filePath) {
      const files = await app.dialogs.showOpenDialogAsync(
        "Select Diagram JSON File",
        null,
        [
          { name: "Diagram JSON Files", extensions: ["diagram.json", "json"] },
          { name: "All Files", extensions: ["*"] },
        ]
      );
      if (!files || files.length === 0) return;
      filePath = files[0];
    }

    let data;
    try {
      data = JSON.parse(fs.readFileSync(filePath, "utf-8"));
    } catch (err) {
      app.dialogs.showAlertDialog("Failed to parse JSON file.\n\n" + err.message);
      return;
    }

    const project = app.project.getProject();
    if (!project) {
      app.dialogs.showAlertDialog("No project is open.");
      return;
    }

    try {
      const dtype = data.diagramType || "UMLClassDiagram";
      if (dtype === "UMLSequenceDiagram" || dtype === "UMLCommunicationDiagram") {
        buildSequenceDiagram(project, data);
      } else {
        buildGenericDiagram(project, data);
      }
    } catch (err) {
      app.dialogs.showAlertDialog("Failed to build diagram.\n\n" + err.message);
      console.error(err);
    }
  });
}

// ========== Generic Diagrams (Class, Component, UseCase, etc.) ==========

function buildGenericDiagram(project, data) {
  const diagramType = data.diagramType || "UMLClassDiagram";
  const diagramName = data.diagramName || "Untitled";
  const elements = data.elements || [];
  const relationships = data.relationships || [];

  const diagram = app.factory.createDiagram({
    id: diagramType,
    parent: project,
    diagramInitializer: (d) => { d.name = diagramName; },
  });
  if (!diagram) throw new Error("Failed to create diagram: " + diagramType);

  const modelParent = diagram._parent;
  const elementMap = {};

  for (const el of elements) {
    const elType = el.type;
    if (!elType) continue;
    const x = el.x || 0;
    const y = el.y || 0;
    const w = el.width || 200;
    const h = el.height || 100;
    const name = el.name || "";

    const view = app.factory.createModelAndView({
      id: elType,
      parent: modelParent,
      diagram: diagram,
      x1: x, y1: y, x2: x + w, y2: y + h,
      modelInitializer: (m) => {
        m.name = name;
        if (el.stereotype !== undefined) m.stereotype = el.stereotype;
        if (el.isAbstract !== undefined) m.isAbstract = el.isAbstract;
        if (el.documentation) m.documentation = el.documentation;
        if (el.isLeaf !== undefined) m.isLeaf = el.isLeaf;
      },
    });

    if (view) {
      const model = view.model;
      if (el.name) elementMap[el.name] = { model, view };

      // Attributes
      if (Array.isArray(el.attributes) && model && model.attributes) {
        for (const attr of el.attributes) {
          const aName = typeof attr === "string" ? attr.split(":")[0].trim() : (attr.name || "attr");
          const aType = typeof attr === "string" ? (attr.split(":")[1] || "").trim() : (attr.type || "");
          app.factory.createModel({
            id: "UMLAttribute", parent: model, field: "attributes",
            modelInitializer: (a) => {
              a.name = aName;
              if (aType) a.type = aType;
            },
          });
        }
      }

      // Operations
      if (Array.isArray(el.operations) && model && model.operations) {
        for (const op of el.operations) {
          app.factory.createModel({
            id: "UMLOperation", parent: model, field: "operations",
            modelInitializer: (o) => { o.name = typeof op === "string" ? op.trim() : (op.name || "op"); },
          });
        }
      }

      // Enum literals
      if (Array.isArray(el.literals) && model && model.literals) {
        for (const lit of el.literals) {
          app.factory.createModel({
            id: "UMLEnumerationLiteral", parent: model, field: "literals",
            modelInitializer: (l) => { l.name = typeof lit === "string" ? lit : (lit.name || "literal"); },
          });
        }
      }
    }
  }

  // Relationships
  for (const rel of relationships) {
    const src = elementMap[rel.from];
    const tgt = elementMap[rel.to];
    if (!src || !tgt) { console.warn("Missing endpoint: " + rel.from + " or " + rel.to); continue; }
    app.factory.createModelAndView({
      id: rel.type || "UMLAssociation",
      parent: modelParent,
      diagram: diagram,
      tailModel: src.model, headModel: tgt.model,
      tailView: src.view, headView: tgt.view,
      x1: src.view.left, y1: src.view.top,
      x2: tgt.view.left, y2: tgt.view.top,
      modelInitializer: (m) => {
        if (rel.name) m.name = rel.name;
        if (rel.stereotype) m.stereotype = rel.stereotype;
      },
    });
  }

  app.diagrams.openDiagram(diagram);
  console.log("Loaded: " + diagramName + " (" + elements.length + " elements, " + relationships.length + " rels)");
}

// ========== Sequence / Communication Diagrams ==========

function buildSequenceDiagram(project, data) {
  const diagramType = data.diagramType || "UMLSequenceDiagram";
  const diagramName = data.diagramName || "Untitled";
  const lifelines = data.lifelines || [];
  const messages = data.messages || [];
  const fragments = data.fragments || [];

  // Create diagram — sequenceDiagramFn auto-creates Collaboration + Interaction
  const diagram = app.factory.createDiagram({
    id: diagramType,
    parent: project,
    diagramInitializer: (d) => { d.name = diagramName; },
  });
  if (!diagram) throw new Error("Failed to create diagram: " + diagramType);

  // The interaction model is diagram._parent
  const interaction = diagram._parent;
  const llMap = {}; // name -> { model, view }

  // Create lifelines: height derived from deepest message
  let maxY = diagramType === "UMLCommunicationDiagram" ? 20 : 400;
  for (const msg of messages) { if (msg.y > maxY) maxY = msg.y; }
  for (const frag of fragments) { const b = (frag.y || 0) + (frag.height || 0); if (b > maxY) maxY = b; }
  const LL_HEIGHT = maxY + 80;
  const LL_WIDTH = 100;

  for (const ll of lifelines) {
    const x = ll.x || 0;
    const y = ll.y || 0;
    const view = app.factory.createModelAndView({
      id: "UMLLifeline",
      parent: interaction,
      diagram: diagram,
      x1: x, y1: y, x2: x + LL_WIDTH, y2: y + LL_HEIGHT,
      modelInitializer: (m) => {
        m.name = ll.name || "";
      },
    });
    if (view && view.model) {
      llMap[ll.name] = { model: view.model, view: view };
    }
  }

  // Create messages
  for (const msg of messages) {
    const y = msg.y || 0;
    const msgSort = msg.messageSort || "synchCall";
    let tailModel = null, headModel = null, tailView = null, headView = null;
    let msgId = "UMLMessage";

    if (msg.from && msg.to && msg.from !== msg.to) {
      const src = llMap[msg.from];
      const tgt = llMap[msg.to];
      if (!src || !tgt) { console.warn("Missing lifeline: " + msg.from + " or " + msg.to); continue; }
      tailModel = src.model;
      headModel = tgt.model;
      tailView = src.view;
      headView = tgt.view;
      msgId = "UMLMessage";
    } else if (!msg.from && msg.to) {
      // Found message (from outside)
      const tgt = llMap[msg.to];
      if (!tgt) { console.warn("Missing lifeline: " + msg.to); continue; }
      headModel = tgt.model;
      headView = tgt.view;
      msgId = "UMLFoundMessage";
    } else if (msg.from && !msg.to) {
      // Lost message (to outside)
      const src = llMap[msg.from];
      if (!src) { console.warn("Missing lifeline: " + msg.from); continue; }
      tailModel = src.model;
      tailView = src.view;
      msgId = "UMLLostMessage";
    } else if (msg.from && msg.to && msg.from === msg.to) {
      // Self message
      const src = llMap[msg.from];
      if (!src) { console.warn("Missing lifeline: " + msg.from); continue; }
      tailModel = src.model;
      headModel = src.model;
      tailView = src.view;
      headView = src.view;
      msgId = "UMLMessage";
    }

    app.factory.createModelAndView({
      id: msgId,
      parent: interaction,
      diagram: diagram,
      tailModel: tailModel, headModel: headModel,
      tailView: tailView, headView: headView,
      x1: tailView ? tailView.left : (headView ? headView.left - 100 : 0),
      y1: y,
      x2: headView ? headView.left : (tailView ? tailView.left + 100 : 0),
      y2: y,
      modelInitializer: (m) => {
        if (msg.label) m.name = msg.label;
        m.messageSort = msgSort;
        if (msg.sequenceNumber) m.sequenceNumber = msg.sequenceNumber;
        if (msg.arguments) m.arguments = msg.arguments;
        if (msg.guard) m.guard = msg.guard;
      },
    });
  }

  // Create combined fragments (alt, opt, loop, etc.)
  for (const frag of fragments) {
    const fx = frag.x || 0;
    const fy = frag.y || 0;
    const fw = frag.width || 600;
    const fh = frag.height || 200;
    const fragView = app.factory.createModelAndView({
      id: "UMLCombinedFragment",
      parent: interaction,
      diagram: diagram,
      x1: fx, y1: fy, x2: fx + fw, y2: fy + fh,
      modelInitializer: (m) => {
        if (frag.operator) m.interactionOperator = frag.operator;
        if (frag.label) m.name = frag.label;
      },
    });
  }

  app.diagrams.openDiagram(diagram);
  console.log("Loaded: " + diagramName + " (" + lifelines.length + " lifelines, " + messages.length + " messages)");
}

exports.init = init;
