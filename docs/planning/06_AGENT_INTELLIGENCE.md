# Agent reasoning and action contracts

## Mandatory live preconditions

The proposed v2 contract preserves the sixteen earlier kinds and adds thirteen. Negotiate versions in the controller envelope. Reject unknown versions and kinds. No automatic downgrade. Every proposed effect now also passes the [live admission contract](03_SYSTEM_ARCHITECTURE.md#live-observation-records). Bind local session, stream epoch, instruction revision and material scene revision independently of model-provided fields. Keep latest captured, latest submitted and model-observed context separate.

A correction cancels old authority immediately. Before any dependent replacement action, obtain fresh post-correction screen evidence and reconcile the new goal through a supported ongoing model session. Reject obsolete stream/revision proposals. Fresh local target checks are required even when the live model has understood the update.

Sampled modes remain explicitly non-compliant fallbacks. Their existing safe action contracts do not grant a live capability label. A live-session failure pauses task input, with fallback offered only after clear disclosure.

## Decision cycle

The coordinator holds the user goal, a short list of desired outcomes and the most recent authoritative revision. Perception joins authorized pixels and semantic controls. The planner chooses one unmet predicate. The generator proposes one action against current target IDs. Schema validation, risk assessment, consent and fresh target checks precede dispatch. The verifier compares the resulting state with the predicate. Recovery handles failure or asks the user about uncertainty. Completion requires evidence for every required outcome.

Use the [twelve-owner architecture](03_SYSTEM_ARCHITECTURE.md#ownership), [asynchronous ownership](CONCURRENCY.md) and [memory limits](MEMORY_ARCHITECTURE.md). Model prose is never an execution path. An incomplete function-call stream has no authority. There is no arbitrary shell, eval, plugin execution or free-form file path action in this initial catalog.

## Planning for an unfamiliar interface

1. Convert speech or text into desired outcomes, explicit constraints, quantities and units, prohibited side effects and references to prior work. Treat names as constraints. Never route from a keyword alone. Clarify missing information that could change the outcome, risk or destination.
2. Discover permitted apps and running windows. For each unmet goal ask which current controls could satisfy it. Match roles, patterns, accessible names, position within a parent and current values against the live scene. When a visual region is the only candidate, require a unique fresh match, grounding evidence and a separate outcome check. Use no saved points, blind chords or learned click lists.
3. Build a small acyclic goal graph. Each node has an ID, prerequisite IDs, allowed change, protected state, evidence predicate, deadline and current status. Prefer a read or reversible navigation that reduces ambiguity. Compare a semantic action, verified physical input and any approved adapter by scope, consequence, evidence quality and expected cost. With no safe route, ask or stop.
4. Propose only the next action. Reconcile the observed delta against the predicted change, invalidate descendants of changed facts and keep unrelated verified progress. No-progress signatures combine predicate, target generation, material state and outcome. Cosmetic changes cannot reset attempts. Block an equivalent effect under a new operation ID when an earlier attempt is unresolved.
5. Close only after rechecking all still-required predicates and protected state in the latest revision. Report verified subgoals, what remains and unknown effects separately. The [eight worked examples](02_FEATURE_ANALYSIS.md#dynamic-task-examples) describe acceptance criteria, never stored recipes.

## Schema

The following conceptual JSON Schema Draft 2020-12 definitions are documentation. They are not installed validators or application code. Provider-specific subsets may require a mechanically equivalent flattened schema. The local validator always enforces the full contract and rejects coercion, unknown fields, nonfinite numbers and malformed Unicode. Size limits also apply before parsing.

A model can name an observation, goal and action only. The controller stamps session ID, task ID, instruction revision, scope epoch, provider revision, operation ID, expiry and cancellation epoch from its own request record. Never accept these authority fields from the model. Target IDs resolve to real, current local records containing process start time, HWND, control or locator, source and geometry. Unknown IDs are rejected. Models cannot directly supply desktop coordinates, executable paths, approval grants or credential values.

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$defs": {"id": {"type":"string","minLength":1,"maxLength":160}},
  "title": "Model proposal v2",
  "type": "object",
  "additionalProperties": false,
  "required": [
    "observation_id",
    "goal_id",
    "action"
  ],
  "properties": {
    "observation_id": {
      "type": "string",
      "minLength": 1,
      "maxLength": 160
    },
    "goal_id": {
      "type": "string",
      "minLength": 1,
      "maxLength": 160
    },
    "action": {
      "oneOf": [
        {
          "type": "object",
          "additionalProperties": false,
          "required": [
            "kind",
            "arguments"
          ],
          "properties": {
            "kind": {
              "const": "point"
            },
            "arguments": {
              "type": "object",
              "additionalProperties": false,
              "required": [
                "target_id",
                "message"
              ],
              "properties": {
                "target_id": {
                  "type": "string",
                  "minLength": 1,
                  "maxLength": 160
                },
                "message": {
                  "type": "string",
                  "minLength": 1,
                  "maxLength": 300
                }
              }
            }
          }
        },
        {
          "type": "object",
          "additionalProperties": false,
          "required": [
            "kind",
            "arguments"
          ],
          "properties": {
            "kind": {
              "const": "click"
            },
            "arguments": {
              "type": "object",
              "additionalProperties": false,
              "required": [
                "target_id"
              ],
              "properties": {
                "target_id": {
                  "type": "string",
                  "minLength": 1,
                  "maxLength": 160
                }
              }
            }
          }
        },
        {
          "type": "object",
          "additionalProperties": false,
          "required": [
            "kind",
            "arguments"
          ],
          "properties": {
            "kind": {
              "const": "double_click"
            },
            "arguments": {
              "type": "object",
              "additionalProperties": false,
              "required": [
                "target_id"
              ],
              "properties": {
                "target_id": {
                  "type": "string",
                  "minLength": 1,
                  "maxLength": 160
                }
              }
            }
          }
        },
        {
          "type": "object",
          "additionalProperties": false,
          "required": [
            "kind",
            "arguments"
          ],
          "properties": {
            "kind": {
              "const": "right_click"
            },
            "arguments": {
              "type": "object",
              "additionalProperties": false,
              "required": [
                "target_id"
              ],
              "properties": {
                "target_id": {
                  "type": "string",
                  "minLength": 1,
                  "maxLength": 160
                }
              }
            }
          }
        },
        {
          "type": "object",
          "additionalProperties": false,
          "required": [
            "kind",
            "arguments"
          ],
          "properties": {
            "kind": {
              "const": "type_text"
            },
            "arguments": {
              "type": "object",
              "additionalProperties": false,
              "required": [
                "target_id",
                "text",
                "mode"
              ],
              "properties": {
                "target_id": {
                  "type": "string",
                  "minLength": 1,
                  "maxLength": 160
                },
                "text": {
                  "type": "string",
                  "maxLength": 4096
                },
                "mode": {
                  "enum": [
                    "insert",
                    "replace_selection"
                  ]
                }
              }
            }
          }
        },
        {
          "type": "object",
          "additionalProperties": false,
          "required": [
            "kind",
            "arguments"
          ],
          "properties": {
            "kind": {
              "const": "scroll"
            },
            "arguments": {
              "type": "object",
              "additionalProperties": false,
              "required": [
                "target_id",
                "axis",
                "steps"
              ],
              "properties": {
                "target_id": {
                  "type": "string",
                  "minLength": 1,
                  "maxLength": 160
                },
                "axis": {
                  "enum": [
                    "vertical",
                    "horizontal"
                  ]
                },
                "steps": {
                  "type": "integer",
                  "minimum": -10,
                  "maximum": 10
                }
              }
            }
          }
        },
        {
          "type": "object",
          "additionalProperties": false,
          "required": [
            "kind",
            "arguments"
          ],
          "properties": {
            "kind": {
              "const": "press_key"
            },
            "arguments": {
              "type": "object",
              "additionalProperties": false,
              "required": [
                "target_id",
                "key"
              ],
              "properties": {
                "target_id": {
                  "type": "string",
                  "minLength": 1,
                  "maxLength": 160
                },
                "key": {
                  "enum": [
                    "TAB",
                    "ENTER",
                    "ESCAPE",
                    "BACKSPACE",
                    "DELETE",
                    "LEFT",
                    "RIGHT",
                    "UP",
                    "DOWN",
                    "HOME",
                    "END",
                    "PAGEUP",
                    "PAGEDOWN"
                  ]
                }
              }
            }
          }
        },
        {
          "type": "object",
          "additionalProperties": false,
          "required": [
            "kind",
            "arguments"
          ],
          "properties": {
            "kind": {
              "const": "hotkey"
            },
            "arguments": {
              "type": "object",
              "additionalProperties": false,
              "required": [
                "target_id",
                "chord_id"
              ],
              "properties": {
                "target_id": {
                  "type": "string",
                  "minLength": 1,
                  "maxLength": 160
                },
                "chord_id": {
                  "type": "string",
                  "minLength": 1,
                  "maxLength": 60
                }
              }
            }
          }
        },
        {
          "type": "object",
          "additionalProperties": false,
          "required": [
            "kind",
            "arguments"
          ],
          "properties": {
            "kind": {
              "const": "drag_and_drop"
            },
            "arguments": {
              "type": "object",
              "additionalProperties": false,
              "required": [
                "source_id",
                "destination_id",
                "duration_ms"
              ],
              "properties": {
                "source_id": {
                  "type": "string",
                  "minLength": 1,
                  "maxLength": 160
                },
                "destination_id": {
                  "type": "string",
                  "minLength": 1,
                  "maxLength": 160
                },
                "duration_ms": {
                  "type": "integer",
                  "minimum": 100,
                  "maximum": 2000
                }
              }
            }
          }
        },
        {
          "type": "object",
          "additionalProperties": false,
          "required": [
            "kind",
            "arguments"
          ],
          "properties": {
            "kind": {
              "const": "open_application"
            },
            "arguments": {
              "type": "object",
              "additionalProperties": false,
              "required": [
                "application_id"
              ],
              "properties": {
                "application_id": {
                  "type": "string",
                  "minLength": 1,
                  "maxLength": 100
                }
              }
            }
          }
        },
        {
          "type": "object",
          "additionalProperties": false,
          "required": [
            "kind",
            "arguments"
          ],
          "properties": {
            "kind": {
              "const": "switch_window"
            },
            "arguments": {
              "type": "object",
              "additionalProperties": false,
              "required": [
                "window_id"
              ],
              "properties": {
                "window_id": {
                  "type": "string",
                  "minLength": 1,
                  "maxLength": 160
                }
              }
            }
          }
        },
        {
          "type": "object",
          "additionalProperties": false,
          "required": [
            "kind",
            "arguments"
          ],
          "properties": {
            "kind": {
              "const": "wait"
            },
            "arguments": {
              "type": "object",
              "additionalProperties": false,
              "required": [
                "predicate_id",
                "maximum_ms"
              ],
              "properties": {
                "predicate_id": {
                  "type": "string",
                  "minLength": 1,
                  "maxLength": 160
                },
                "maximum_ms": {
                  "type": "integer",
                  "minimum": 1,
                  "maximum": 5000
                }
              }
            }
          }
        },
        {
          "type": "object",
          "additionalProperties": false,
          "required": [
            "kind",
            "arguments"
          ],
          "properties": {
            "kind": {
              "const": "verify"
            },
            "arguments": {
              "type": "object",
              "additionalProperties": false,
              "required": [
                "predicate_id"
              ],
              "properties": {
                "predicate_id": {
                  "type": "string",
                  "minLength": 1,
                  "maxLength": 160
                }
              }
            }
          }
        },
        {
          "type": "object",
          "additionalProperties": false,
          "required": [
            "kind",
            "arguments"
          ],
          "properties": {
            "kind": {
              "const": "request_confirmation"
            },
            "arguments": {
              "type": "object",
              "additionalProperties": false,
              "required": [
                "candidate_id"
              ],
              "properties": {
                "candidate_id": {
                  "type": "string",
                  "minLength": 1,
                  "maxLength": 160
                }
              }
            }
          }
        },
        {
          "type": "object",
          "additionalProperties": false,
          "required": [
            "kind",
            "arguments"
          ],
          "properties": {
            "kind": {
              "const": "complete_task"
            },
            "arguments": {
              "type": "object",
              "additionalProperties": false,
              "required": [
                "goal_ids"
              ],
              "properties": {
                "goal_ids": {
                  "type": "array",
                  "items": {
                    "type": "string",
                    "minLength": 1,
                    "maxLength": 160
                  },
                  "minItems": 1,
                  "maxItems": 40,
                  "uniqueItems": true
                }
              }
            }
          }
        },
        {
          "type": "object",
          "additionalProperties": false,
          "required": [
            "kind",
            "arguments"
          ],
          "properties": {
            "kind": {
              "const": "stop"
            },
            "arguments": {
              "type": "object",
              "additionalProperties": false,
              "required": [
                "reason"
              ],
              "properties": {
                "reason": {
                  "type": "string",
                  "minLength": 1,
                  "maxLength": 300
                }
              }
            }
          }
        },
        {
          "type": "object", "additionalProperties": false,
          "required": ["kind", "arguments"],
          "properties": {
            "kind": {"const": "move_pointer"},
            "arguments": {
              "type": "object", "additionalProperties": false,
              "required": ["target_id"],
              "properties": {"target_id":{"$ref":"#/$defs/id"}}
            }
          }
        },
        {
          "type": "object", "additionalProperties": false,
          "required": ["kind", "arguments"],
          "properties": {
            "kind": {"const": "select_text"},
            "arguments": {
              "type": "object", "additionalProperties": false,
              "required": ["target_id","range_id"],
              "properties": {"target_id":{"$ref":"#/$defs/id"},"range_id":{"$ref":"#/$defs/id"}}
            }
          }
        },
        {
          "type": "object", "additionalProperties": false,
          "required": ["kind", "arguments"],
          "properties": {
            "kind": {"const": "clipboard"},
            "arguments": {
              "type": "object", "additionalProperties": false,
              "required": ["operation","target_id","transfer_id"],
              "properties": {"operation":{"enum":["copy","cut","paste"]},"target_id":{"$ref":"#/$defs/id"},"transfer_id":{"$ref":"#/$defs/id"}}
            }
          }
        },
        {
          "type": "object", "additionalProperties": false,
          "required": ["kind", "arguments"],
          "properties": {
            "kind": {"const": "close_application"},
            "arguments": {
              "type": "object", "additionalProperties": false,
              "required": ["application_id","window_id"],
              "properties": {"application_id":{"$ref":"#/$defs/id"},"window_id":{"$ref":"#/$defs/id"}}
            }
          }
        },
        {
          "type": "object", "additionalProperties": false,
          "required": ["kind", "arguments"],
          "properties": {
            "kind": {"const": "manage_window"},
            "arguments": {
              "type": "object", "additionalProperties": false,
              "required": ["window_id","operation","layout_id"],
              "properties": {"window_id":{"$ref":"#/$defs/id"},"operation":{"enum":["minimize","maximize","restore","move","resize"]},"layout_id":{"$ref":"#/$defs/id"}}
            }
          }
        },
        {
          "type": "object", "additionalProperties": false,
          "required": ["kind", "arguments"],
          "properties": {
            "kind": {"const": "manage_tab"},
            "arguments": {
              "type": "object", "additionalProperties": false,
              "required": ["operation","context_id","subject_id"],
              "properties": {"operation":{"enum":["open","switch","close"]},"context_id":{"$ref":"#/$defs/id"},"subject_id":{"$ref":"#/$defs/id"}}
            }
          }
        },
        {
          "type": "object", "additionalProperties": false,
          "required": ["kind", "arguments"],
          "properties": {
            "kind": {"const": "inspect_screen"},
            "arguments": {
              "type": "object", "additionalProperties": false,
              "required": ["scope_id"],
              "properties": {"scope_id":{"$ref":"#/$defs/id"}}
            }
          }
        },
        {
          "type": "object", "additionalProperties": false,
          "required": ["kind", "arguments"],
          "properties": {
            "kind": {"const": "find_element"},
            "arguments": {
              "type": "object", "additionalProperties": false,
              "required": ["scope_id","query_id"],
              "properties": {"scope_id":{"$ref":"#/$defs/id"},"query_id":{"$ref":"#/$defs/id"}}
            }
          }
        },
        {
          "type": "object", "additionalProperties": false,
          "required": ["kind", "arguments"],
          "properties": {
            "kind": {"const": "clarify"},
            "arguments": {
              "type": "object", "additionalProperties": false,
              "required": ["question_id"],
              "properties": {"question_id":{"$ref":"#/$defs/id"}}
            }
          }
        },
        {
          "type": "object", "additionalProperties": false,
          "required": ["kind", "arguments"],
          "properties": {
            "kind": {"const": "manage_file"},
            "arguments": {
              "type": "object", "additionalProperties": false,
              "required": ["operation","item_id","plan_id"],
              "properties": {"operation":{"enum":["search","open","create_file","create_folder","rename","copy","move","save","recycle"]},"item_id":{"$ref":"#/$defs/id"},"plan_id":{"$ref":"#/$defs/id"}}
            }
          }
        },
        {
          "type": "object", "additionalProperties": false,
          "required": ["kind", "arguments"],
          "properties": {
            "kind": {"const": "navigate"},
            "arguments": {
              "type": "object", "additionalProperties": false,
              "required": ["tab_id","destination_id"],
              "properties": {"tab_id":{"$ref":"#/$defs/id"},"destination_id":{"$ref":"#/$defs/id"}}
            }
          }
        },
        {
          "type": "object", "additionalProperties": false,
          "required": ["kind", "arguments"],
          "properties": {
            "kind": {"const": "transfer_file"},
            "arguments": {
              "type": "object", "additionalProperties": false,
              "required": ["direction","item_id","endpoint_id"],
              "properties": {"direction":{"enum":["upload","download"]},"item_id":{"$ref":"#/$defs/id"},"endpoint_id":{"$ref":"#/$defs/id"}}
            }
          }
        },
        {
          "type": "object", "additionalProperties": false,
          "required": ["kind", "arguments"],
          "properties": {
            "kind": {"const": "system_control"},
            "arguments": {
              "type": "object", "additionalProperties": false,
              "required": ["control_id","operation","request_id"],
              "properties": {"control_id":{"$ref":"#/$defs/id"},"operation":{"enum":["inspect","set_volume","set_brightness"]},"request_id":{"$ref":"#/$defs/id"}}
            }
          }
        }
      ]
    }
  }
}
```

The same result schema applies to every supported action. A result contains an attempted-delivery receipt when relevant and separate verification status. The trusted verifier writes VERIFIED. Provider requests to complete or stop return through this schema, without granting authority to execute additional input.

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "title": "Action result",
  "type": "object",
  "additionalProperties": false,
  "required": [
    "operation_id",
    "kind",
    "status",
    "receipt",
    "evidence_ids",
    "error"
  ],
  "properties": {
    "operation_id": {
      "type": "string",
      "minLength": 1,
      "maxLength": 160
    },
    "kind": {
      "enum": [
        "point",
        "click",
        "double_click",
        "right_click",
        "type_text",
        "scroll",
        "press_key",
        "hotkey",
        "drag_and_drop",
        "open_application",
        "switch_window",
        "wait",
        "verify",
        "request_confirmation",
        "complete_task",
        "stop",
        "move_pointer",
        "select_text",
        "clipboard",
        "close_application",
        "manage_window",
        "manage_tab",
        "inspect_screen",
        "find_element",
        "clarify",
        "manage_file",
        "navigate",
        "transfer_file",
        "system_control"
      ]
    },
    "status": {
      "enum": [
        "VERIFIED",
        "FAILED",
        "BLOCKED",
        "CANCELLED",
        "UNKNOWN"
      ]
    },
    "receipt": {
      "oneOf": [
        {
          "type": "null"
        },
        {
          "type": "object",
          "additionalProperties": false,
          "required": [
            "backend",
            "admitted_ns",
            "completed_ns",
            "events_sent"
          ],
          "properties": {
            "backend": {
              "enum": [
                "UIA",
                "SENDINPUT",
                "BROWSER",
                "LAUNCH",
                "LOCAL_CONTROL",
                "WINDOW",
                "CLIPBOARD",
                "FILE",
                "SYSTEM",
                "OBSERVATION"
              ]
            },
            "admitted_ns": {
              "type": "integer",
              "minimum": 0,
              "maximum": 9007199254740991
            },
            "completed_ns": {
              "type": [
                "integer",
                "null"
              ],
              "minimum": 0
            },
            "events_sent": {
              "type": "integer",
              "minimum": 0,
              "maximum": 8192
            }
          }
        }
      ]
    },
    "evidence_ids": {
      "type": "array",
      "items": {
        "type": "string",
        "minLength": 1,
        "maxLength": 160
      },
      "maxItems": 40,
      "uniqueItems": true
    },
    "error": {
      "oneOf": [
        {
          "type": "null"
        },
        {
          "type": "object",
          "additionalProperties": false,
          "required": [
            "stage",
            "code",
            "raw_message"
          ],
          "properties": {
            "stage": {
              "type": "string",
              "minLength": 1,
              "maxLength": 80
            },
            "code": {
              "type": "string",
              "minLength": 1,
              "maxLength": 80
            },
            "raw_message": {
              "type": "string",
              "maxLength": 4096
            }
          }
        }
      ]
    }
  },
  "allOf": [
    {
      "if": {"properties": {"status": {"const": "VERIFIED"}}},
      "then": {"properties": {"evidence_ids": {"minItems": 1}, "error": {"type": "null"}}}
    }
  ]
}
```

## Per-action enforcement

The timeout is an initial local deadline, including prerequisite checks for that operation. An app reaction beyond it yields a blocked, failed or unknown outcome. Planning and provider calls have independent deadlines and cannot extend the five-second launch limit. All mutations require Act, a live session grant, current target identity and local epoch admission. Guide allows overlay pointing, scoped inspection and discovery, clarification, bounded wait, verification, requests for review, completion proposals and safe termination. Guide cannot mutate the desktop. Longer file or network completion uses later read-only waits bounded by the task deadline. An admission timeout cannot establish nondelivery.

|Kind|Inputs and additional validation|Permission and precondition|Deadline|Retry and failure|Required evidence or output|
|---|---|---|---|---|---|
|point|Current target and bounded explanation|Within observation scope, overlay only|1 s|Refresh once if source changed, otherwise withdraw|Overlay attached to current region, no desktop mutation|
|click|One target with permitted invoke or physical region|Current foreground/hit-test for physical input, effect classified|2 s|No blind repeated click. Known nondelivery may retry once after refresh.|Expected app predicate, successful Invoke alone insufficient|
|double_click|One target, backend implements bounded double input|Open/edit effect understood, timing uses OS setting|2 s|Partial input is Unknown. Never repeat a possibly delivered pair.|Expected opening/selection state|
|right_click|One target|Context menu allowed in scope, new popup identity inspected|2 s|No retry while popup state unknown|Current menu and intended target association|
|type_text|At most 4096 characters, explicit insert or replace-selection|Editable target, nonpassword field, known document and selection. Replacement reviewed when consequential.|5 s per bounded segment|No replay after partial delivery. Read back and reconcile.|Exact document content or justified normalization against intended text|
|scroll|Axis and signed steps, reject zero|Scrollable target and current focus, bounded amount|2 s|One refreshed retry after known no-effect failure|Viewport/control position changes in intended direction|
|press_key|Allowlisted key, no free scan code|Reclassify Enter, Delete and other effect-bearing keys by actual context|2 s|Unknown effect blocks retry|Predicate for focus, navigation or content change|
|hotkey|Local chord ID from supported registry|Registry defines full effect and allowed context. No OS security or shell shortcuts.|2 s|Partial chord releases only owned keys and returns Unknown|Expected application state and no lingering agent-owned modifier|
|drag_and_drop|Current source and destination, 100–2000 ms requested duration|Both endpoints in scope, known copy/move effect, no prohibited destination|3 s|Interrupted partial drag is Unknown. No automatic retry.|Destination content/state and source state checked independently|
|open_application|Approved application ID|Local manifest resolves exact Win32 path or allowed UWP URI, no shell construction|5 s total|No overlapping retries. Late window does not regain authority.|Fresh process/start-time and ready visible window|
|switch_window|Known window ID|Approved app, same user desktop, normal integrity|2 s|One attempt after current re-resolution only|Actual foreground matches identity. SetForegroundWindow return insufficient|
|wait|Known state predicate and bounded duration|Observation scope only|At most 5 s|No unbounded polling. Scheduler may make another bounded wait within task budget.|Predicate satisfied from new observation or timeout|
|verify|Known predicate|Read permission, no effect|3 s|One fresh read allowed, then Unknown|Independent UIA, DOM, visual or approved artifact evidence|
|request_confirmation|Pending candidate ID|Trusted controller computes effect and review text|60 s review expiry|Timeout/decline blocks. Model cannot grant approval.|Local answer linked to exact effect, no mutation|
|complete_task|Nonempty known goal IDs|All required goals included and independently verified|1 s|Reject unsupported success claim, continue or report partial|Controller-authored summary with evidence and remaining gaps|
|stop|Bounded reason from model requests safe termination|Local controller may only reduce authority. Independent user Stop bypasses the model|Local revocation target under 100 ms p95|Idempotent, no restart for this session|Local revocation recorded and cleanup acknowledgements or Unknown|
|move_pointer|Current grounded target, bounded motion|Act, hover consequences classified|2 s|Cancel on obstruction or changed geometry|Current cursor hit and requested hover state|
|select_text|Exact range and document version|Readable nonsecret control, selection effect allowed|2 s|Re-resolve ambiguity before changing selection|Read back range and normalized text in same document|
|clipboard|Source selection or destination and single-use transfer|Explicit clipboard grant, review destructive cut or disclosure|3 s|Abort if sequence or format changed. No repeat after partial cut|Sequence and content comparison, source removal for cut, destination readback for paste|
|close_application|Exact instance and affected window set|Safe close only, review additional windows and unsaved data|5 s|Pause on save, discard or blocked dialog. Never force kill|All agreed windows closed, retained windows and requested saves checked|
|manage_window|Versioned placement ID for approved display or state|Same desktop, supported operation, safe work area|3 s|Rebind after DPI changes, stop on refusal|Fresh bounds or window state, unchanged unrelated windows|
|manage_tab|Approved new-tab intent for open, exact live tab ID otherwise|One tab per ticket. Check profile, ownership, unload risk|5 s|Ambiguous attribution or dirty form pauses, no speculative retry|Creation or closure event and identity set difference, or selected identity|
|inspect_screen|Current granted region only|Read-only, no capture grant change|2 s|Refresh once or report unavailable|Timestamped filtered scene and provenance from ongoing stream|
|find_element|Known goal constraint and permitted surface|Read-only scoped search|3 s|Duplicate, hidden or stale hits require clarification or refresh|Live candidate IDs with roles, provenance and ambiguity|
|clarify|One unresolved field, local option set|Trusted panel renders neutral question|60 s|No answer pauses. Never take first match|Explicit user choice bound to new revision, no approval|
|manage_file|Approved item or parent and exact local change descriptor|Root read grant, separate write, overwrite or recycle review|5 s admission|On collision stop. Never redo uncertain writes|Stable result identity and content, both locations for move, recovery record for recycle|
|navigate|Bound URL or search intent, verified current origin|Navigation and data disclosure grant|5 s|Recheck redirects, popup and credential handoff|Fresh destination identity, final origin and requested page state|
|transfer_file|Approved content version or offered resource, exact endpoint and local destination|Explicit per-transfer review before first byte|5 s admission|Partial or uncertain transfers remain unresolved. Never auto-run|Completed saved artifact or independently visible remote attachment|
|system_control|Exact device and requested absolute value or resource query|Read grant or reviewed bounded setting change, no elevation|3 s|Wrong device, inaccessible range or protected surface blocks|Fresh resource value with time or effective setting on same device|

Input timing targets require [X5](14_TESTING_STRATEGY.md#x5-interruption-and-cancellation). A deadline cannot force Windows to undo an already issued event. Never report atomic rollback.

## Extended workflows

**Proposed by AI.** The 29 kinds above are requests. Even a control request carries no local authority. The controller reclassifies each click, keystroke, navigation, drop or paste according to the effect it can cause, including implicit upload, submit, call, send, deletion or order. A generic action cannot bypass a disabled effect.

**Internal only.** Continuous capture, masking, UIA/DOM reads, installed/running app inventory, file and tab indexing, grounding, clock checks, creation of evidence and grants, clipboard custody, approval text, cancellation, deduplication and completion decisions belong to trusted owners. Inspection proposals query the current authorized state. They cannot trigger new capture permissions or substitute for a live stream. Resolve every ID against an unexpired local record for this user, session, goal, source, generation and revision. Reject mismatched ID types even when syntactically valid.

**Trusted user controls.** Only local controls grant scope, approve an exact effect, select an identity, extend a limit, choose fallback, enter credentials, pay or Resume. Pause and physical takeover revoke further input immediately and keep the sharing state visible. Private takeover also closes media. Resume requires fresh grants, a requalified stream, a reconciled goal and current evidence. User Stop works from every state, ends the session and cannot be undone by a model. Correction onset invalidates old work before transcription finishes.

**Local argument records.** A range binds document revision and offsets. A transfer binds source, destination, format, content digest and expiry. A layout binds display, requested bounds or window state. A new-tab intent contains no existing tab authority. A file plan binds a root, item or parent, operation, expected version, optional child name and destination. A system request binds an observed device, readable metric or supported value range. All are generated locally from validated goals and inspected objects. Sensitive values stay local. Titles and array positions are labels only.

**Result invariants.** A verified result needs at least one newly resolved evidence reference for the corresponding predicate and operation, with channel, timing, identity and comparison. Revalidate these facts outside the schema. Zero delivered events, stale proof or a receipt alone cannot prove a change. Controller decisions have their own control-event evidence. Receipt may be null before admission. A partial irreversible effect stays UNKNOWN until reconciled. A cancelled task can contain already verified subgoals. Preserve the exact stage and raw error privately, including an untruncated local view if the bounded record cannot hold it.

All direct adapters remain disabled until their individual validators, effect checks, evidence readers and user-run gates exist. A file search is read-only within the approved root. Opening a document still changes desktop state. File management, tab management, transfers and system controls may use a reviewed port or separately validated UI actions. Every mutating substep consumes its own ticket. MCP has no generic execution kind. Map only reviewed tools to an existing contract or complete a versioned contract review first.

Saving through Notepad requires the real Save workflow, specific path review, collision handling and approved independent file readback. Cross-app transfer holds a scoped in-memory value with provenance. Clipboard fallback, if later enabled, requires an explicit grant, bounded content and restoration only when the clipboard still contains the agent's value.

## Recovery and completion

A target that moves is re-resolved. An unexpected modal pauses and asks for scope when needed. A slow application receives bounded event waits. A repeated unmet predicate after two attempts pauses. Distinguish known nondelivery, known failure and uncertain delivery. Only the first two can qualify for the single safe retry, after freshness checks. A send, upload, purchase or other irreversible effect is never retried automatically.

Store operation IDs for the task lifetime and reject duplicates even after a provider reconnect. An uncertain external effect is reconciled before any alternative operation. A user correction may retain already verified facts while invalidating every old approval and proposal. The UI reports partial completion and raw errors privately. Prompt text, a generated plan or a successful input API call cannot establish task success.
