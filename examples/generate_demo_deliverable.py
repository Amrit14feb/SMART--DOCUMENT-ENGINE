"""Demonstrates the new visual-aware deliverable pipeline end-to-end.

This script builds a structured report the same shape that
app.intelligence.structured_report_generator + app.deliverable.visual_planner
would produce from a live LLM call, then runs it through the upgraded
exporters. It exists so the deliverable pipeline (visual_planner ->
renderers -> docx/pdf exporters) can be demonstrated and inspected without
requiring network access to the LLM provider.

The section content below is a hand-written summary of this repository's
own sample document (data/normalized + data/knowledge from the
"satellite-on-a-chip" research proposal already checked into data/), used
here purely as a realistic worked example.

The "Key Contributors and Institutional Network" section is NOT
hand-written: its diagram is built live from data/knowledge/knowledge_graph.json
via app.deliverable.graph_diagram, exactly as it would be for any real
document processed by the pipeline. That's the one part of this demo that
is genuinely automatic, not simulated.

Run with: python -m examples.generate_demo_deliverable
"""

import os

from app.deliverable.graph_diagram import build_knowledge_graph_diagram_data
from app.exporters.docx_exporter import export_report
from app.exporters.pdf_exporter import export_pdf


def build_demo_report():
    # This diagram is built live from the project's real extracted
    # knowledge graph -- nothing here is hand-authored.
    contributors_diagram = build_knowledge_graph_diagram_data()

    report = {
        "title": "An Endured Satellite-on-a-Chip for Deep Space Missions",
        "sections": [
            {
                "heading": "Executive Summary",
                "content": (
                    "This proposal comes from the SpaceLab research group at UFSC, one of the "
                    "first groups worldwide active in the 'new space' movement. The group "
                    "designed, built, and launched FloripaSat-1, a 965-gram satellite that went "
                    "operational the same day it reached orbit in December 2019. Building on that "
                    "experience, the current research aims to consolidate a satellite's service-"
                    "platform functions onto a single chip -- a Satellite-on-a-Chip (SAToC) -- in "
                    "collaboration with microelectronics researchers targeting radiation-hardened "
                    "FPGA devices, designed in a fabless network and fabricated abroad. The "
                    "underlying goal is to improve reliability and processing power in embedded "
                    "space systems while respecting the strict energy budgets of spacecraft, "
                    "ultimately building toward technological independence for future Brazilian "
                    "space missions."
                ),
                "visual": {"visual_type": "none"},
            },
            {
                "heading": "Research Context and Motivation",
                "content": (
                    "On-board systems are taking on more autonomy, both for spacecraft attitude "
                    "control and for pre-processing data before it reaches the ground. The idea of "
                    "consolidating a satellite's functionality onto a single chip is not new -- it "
                    "was first floated in the small-satellite community in the 1990s -- but export "
                    "restrictions (ITAR) on radiation-hardened processors have made it strategically "
                    "important for groups outside a handful of countries to build their own path to "
                    "this technology. The proposed approach uses general-purpose ('blank') FPGAs to "
                    "implement soft-core equivalents of restricted components. The group's earlier "
                    "work already produced a 'satellite-on-a-board' prototype and contributed FPGA-"
                    "based payload processors to the ESA-funded GOMX-5 mission, giving this proposal "
                    "a track record rather than a standing start."
                ),
                "visual": {"visual_type": "none"},
            },
            {
                "heading": "Satellite-on-a-Chip System Architecture",
                "content": (
                    "The SAToC brings together the subsystems that make up a satellite's service "
                    "platform -- On-Board Data Handling, Telemetry & Telecommand, the Electric Power "
                    "System, and Attitude Determination & Control -- around a shared multiprocessor "
                    "system-on-chip. Processor options under active investigation include RISC-V, "
                    "LEON3, and ARM cores, scheduled by a real-time operating system: FreeRTOS for "
                    "the RISC-V and MSP430 implementations, RTEMS for LEON3-based ones. A Software-"
                    "Defined Radio module is also being integrated to support next-generation "
                    "communication links. Not every mission needs every module -- the architecture "
                    "is deliberately modular so a given spacecraft only carries the subsystems its "
                    "mission profile actually requires."
                ),
                "visual": {
                    "visual_type": "diagram",
                    "diagram": {
                        "nodes": [
                            "On-Board Data Handling",
                            "Telemetry & Telecommand",
                            "Electric Power System",
                            "Attitude Determination & Control",
                            "Processor Cores (RISC-V / LEON3 / ARM)",
                            "Real-Time OS (FreeRTOS / RTEMS)",
                            "Software-Defined Radio",
                        ],
                        "edges": [
                            {"from": "On-Board Data Handling", "to": "Processor Cores (RISC-V / LEON3 / ARM)", "label": "runs on"},
                            {"from": "Telemetry & Telecommand", "to": "Processor Cores (RISC-V / LEON3 / ARM)", "label": "runs on"},
                            {"from": "Electric Power System", "to": "Processor Cores (RISC-V / LEON3 / ARM)", "label": "monitored by"},
                            {"from": "Attitude Determination & Control", "to": "Processor Cores (RISC-V / LEON3 / ARM)", "label": "runs on"},
                            {"from": "Processor Cores (RISC-V / LEON3 / ARM)", "to": "Real-Time OS (FreeRTOS / RTEMS)", "label": "scheduled by"},
                            {"from": "Telemetry & Telecommand", "to": "Software-Defined Radio", "label": "uses"},
                            {"from": "Software-Defined Radio", "to": "Processor Cores (RISC-V / LEON3 / ARM)", "label": "integrated with"},
                        ],
                    },
                },
            },
            {
                "heading": "Key Contributors and Institutional Network",
                "content": (
                    "The proposal is led by Eduardo Augusto Bezerra at UFSC's SpaceLab, with prior "
                    "collaboration at UFRGS and a PhD completed at the University of Sussex. Financial "
                    "and institutional support has come from the Brazilian Space Agency and CNPq, "
                    "under INPE's supervision, and SpaceLab's earlier FPGA payload work was carried "
                    "out in partnership with the European Space Agency through the GOMX-5 mission. "
                    "The diagram below is generated directly from the project's own entity and "
                    "relationship extraction stage -- it is not hand-drawn."
                ),
                "visual": {
                    "visual_type": "diagram",
                    "diagram": contributors_diagram,
                },
            },
            {
                "heading": "Reliability and Verification Methodology",
                "content": (
                    "At the component level, the main concern is reliability: SRAM-based FPGAs are "
                    "vulnerable to single-event upsets that flip stored bits, and the group's fault-"
                    "injection methodology uses a gate-level netlist to identify the faults worth "
                    "testing against, rather than exhaustively simulating every possible fault. A "
                    "temporal-redundancy technique from earlier PhD work, together with a checkpoint/"
                    "recovery module that can restore a process to its last known-good state, forms "
                    "the current fault-tolerance approach, and a design flow addressing FinFET-era "
                    "NBTI degradation is also in place. At the system level, verification relies on a "
                    "Universal Verification Methodology-based simulation environment capable of "
                    "injecting realistic noise, complemented by hardware-in-the-loop testing on actual "
                    "hardware."
                ),
                "visual": {"visual_type": "none"},
            },
            {
                "heading": "Project Lifecycle",
                "content": (
                    "Project management follows the phase structure typically used for space-systems "
                    "development. Each phase produces its own documentation package -- source code, "
                    "schematics, test procedures and setups -- and is signed off at a formal design-"
                    "review meeting before the project advances to the next phase."
                ),
                "visual": {
                    "visual_type": "flowchart",
                    "flowchart": {
                        "steps": [
                            "Feasibility",
                            "Preliminary Definition",
                            "Detailed Definition",
                            "Qualification and Production",
                            "Operation / Utilisation",
                            "Disposal",
                        ]
                    },
                },
            },
            {
                "heading": "Risk Assessment",
                "content": (
                    "Three main risks were identified and scored on severity and probability "
                    "(1-5 each, multiplied for a magnitude score out of 25). All three currently "
                    "sit in the low-to-medium band, and each already has a mitigation plan in place."
                ),
                "visual": {
                    "visual_type": "table",
                    "table": {
                        "columns": ["Risk", "Severity", "Probability", "Magnitude", "Mitigation"],
                        "rows": [
                            [
                                "Human resources availability",
                                "3", "2", "6 (Low)",
                                "5 ongoing PhD theses plus 5 Master's students partnered with PhD researchers",
                            ],
                            [
                                "Infrastructure availability",
                                "4", "1", "4 (Low)",
                                "SpaceLab already has the needed infrastructure; partner labs can provide extra support",
                            ],
                            [
                                "Research grant availability",
                                "4", "2", "8 (Medium)",
                                "Funding secured for two years from the Brazilian Space Agency and ESA; new sources pursued continually",
                            ],
                        ],
                    },
                },
            },
            {
                "heading": "Expected Results and Conclusion",
                "content": (
                    "The proposal expects two parallel outcomes. First, establishing a partner "
                    "ecosystem in the VLSI design chain to support development of a radiation-"
                    "hardened FPGA, currently in its conception phase. Second, continuing to mature "
                    "the SAToC components already validated in earlier work -- assembled per mission "
                    "according to each mission's actual requirements rather than all at once. Both "
                    "tracks are expected to draw new Master's and PhD researchers into the field, and "
                    "both move Brazil closer to technological independence in space-grade on-board "
                    "processing."
                ),
                "visual": {"visual_type": "none"},
            },
        ],
    }

    return report


def main():
    report = build_demo_report()

    os.makedirs("outputs", exist_ok=True)

    docx_path = export_report(report, "outputs/satellite_on_a_chip_report.docx")
    print(f"Word deliverable written to: {docx_path}")

    pdf_path = export_pdf(report, "outputs/satellite_on_a_chip_report.pdf")
    print(f"PDF deliverable written to: {pdf_path}")


if __name__ == "__main__":
    main()
