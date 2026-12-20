#set document(title: "Requirements-Driven Mutation Feedback for LLM-Generated Assertions", author: "Team 1")
#set page(paper: "a4", margin: (x: 23mm, top: 23mm, bottom: 22mm),
  header: context if counter(page).get().first() > 1 [
    #set text(size: 8.5pt)
    Requirements-Driven Mutation Feedback #h(1fr) Team 1
    #v(-5pt)
    #line(length: 100%,stroke: 0.4pt)
  ], footer: context align(center,text(size:9pt)[#counter(page).display()]))
#set text(font:"Libertinus Serif",size:11pt,lang:"en")
#set par(justify:true,leading:0.55em)
#set heading(numbering:"1.1")
#show heading.where(level:1): set text(size:14pt)
#show heading.where(level:2): set text(size:12pt)
#show raw: set text(size:9pt)
#set table(stroke:none,inset:(x:6pt,y:4pt),align:(left,center,center,center,center))
#let rule=table.hline(stroke:0.55pt)
#let caption(body)=block(above:8pt,below:5pt,text(size:10pt,body))
#align(center)[
  #text(size:19pt,weight:"bold")[Requirements-Driven Mutation Feedback\ for LLM-Generated Assertions]
  #v(5pt)
  #text(size:12pt)[Team 1] #linebreak()
  #text(size:10pt)[20 December 2026]
]
#v(4pt)
#block(inset:(x:9mm))[
  #set text(size:10pt)
  *Abstract.* A test that rejects a faulty implementation can also reject an allowed change. We investigate whether examples of permitted behavior help select assertions from a fixed pool of language model outputs. We assign two contracts to each of 20 Python functions and replay 320 archived assertions across two prompt settings. For flexible contracts in the first setting, selection using violations alone rejected 16 of 40 allowed outputs and caught 34 of 40 content errors. Equal weighting of violations and permitted variations reduced these counts to 6 and 28. A follow-up policy that prioritizes detection caught 34 errors and rejected 12 allowed outputs. The two additional fully successful cases both concerned list order. In the second setting, the three selectors tied under the default candidate order. A separate shipping demonstration applies 11 source edits linked to ten requirements. These results show that feedback about permitted behavior can affect assertion selection, with gains constrained by candidate diversity and tie handling.

  *Keywords* #h(0.6em) mutation testing, test oracles, requirements, large language models
]
= Introduction
A mutation that reverses a list may reveal an ordering fault. It may also expose a test that assumes an order the contract leaves open. A conventional kill records the same event in both cases. The requirement determines which behavior the test should accept.

For example, a function returns the positive values in a list. For an input containing 3, −2, 1 and 4, the implementation returns $[3,1,4]$. An exact assertion rejects $[4,1,3]$. Sorting both outputs before comparison accepts the reversal and still detects a missing item. A check that merely requires a non-null result accepts both. Selecting among these three predicates requires evidence about both valid and invalid behavior.

We study two questions. *RQ1* asks how adding permitted variations to violation feedback affects detection and false rejection when both selectors see the same candidate assertions. *RQ2* asks how sensitive the effect is to the starting test shown in the prompt and to the order of candidates. We provide a runnable shipping example, a paired-contract replay benchmark and a comparison of three selection rules.

= Related work
MuTAP uses surviving mutants to guide additional test generation #box[\[1\]]. Meta's Automated Compliance Hardening (ACH) generates faults tied to specific concerns and tests for uncaught faults #box[\[2\]]. TestSuiteBench links individual requirements to mutants in application-level evaluation #box[\[3\]]. Aggarwal and Hu study tests that constrain details beyond a task specification #box[\[4\]]. We examine how the same edit changes status under two requirements and whether using that distinction during selection affects other outputs. Our baselines isolate the selection step. We use these systems as conceptual precedents.

#pagebreak()
= Method
== Requirements and executable changes
A structured software requirements specification (SRS) associates an identifier and a short rule with executable examples. For the shipping case the SRS gives an input, expected price or exception, and a source replacement for each requirement. For the replay, a rule selects output transformations and the benchmark supplies the expected value. Codex drafted the rules, substitutions and labels from the existing implementation and examples. The SRS is a study fixture. A permitted variation changes an observable value within the contract. A semantically equivalent mutant would leave observable behavior unchanged.

#caption[*Table 1.* Feedback transformations under the flexible requirements. Under exact equality, both edits in each row violate the contract.]
#table(columns:(1fr,1.5fr,1.4fr,1.3fr),rule,
  [*Rule*],[*Permitted difference*],[*Variation*],[*Violation*],rule,
  [STR-1],[Letter case],[Lowercase],[Prepend X],
  [LST-1],[Item order],[Reverse],[Drop first item],
  [STR-2],[Outer whitespace],[Prepend space],[Prepend X],
  [NUM-1],[Absolute error ≤ 0.01],[Add 0.005],[Add 0.1],rule)

== Feedback and selection
The system evaluates each candidate on the reference and excludes those that fail. For a reference-passing candidate $a$, let $M(a)$ count the feedback violations it accepts and $R(a)$ count the permitted feedback outputs it rejects. For each contract it returns the earliest candidate with minimum loss.

#align(center)[
  $ L_"violations"(a) = M(a) quad L_"equal"(a) = M(a) + R(a) $
  $ L_"priority"(a) = 2 M(a) + R(a) $
]
The violation-only selector ignores permitted examples. Equal weighting permits a tie between an exact check that rejects one valid change and a weak check that misses one fault. We added the priority rule after observing this trade-off. With one allowed edit, a weight of two prevents any reduction in false rejections from compensating for a missed feedback fault. For strict contracts both edits are faults and the three policies give identical rankings.

== Source-level demonstration
We apply each replacement separately to the shipping function and run the 17 tests from the prior feedback round. A mutation must alter the named requirement's expected result at its witness input. A permitted edit must pass all ten SRS examples. The harness rejects stale edit locations and label conflicts. It identifies tests that reject allowed changes and removes a reviewed exact-message assertion when the exception-type check already covers the same input. It generates one test from each remaining uncovered requirement, then verifies the reference and reruns every variant. Any unresolved discrepancy stops the repair.

The SRS and replacement operators are authored fixtures. The implementation automates edit application, test execution, selection and template-based repair. It assumes a trusted, structured document and explicit examples. Free-text extraction and independent agent judgments remain research questions.

#pagebreak()
= Experimental design
We reuse 20 synthetic functions from our prior exploratory pilot, five per family in Table 1. Each has one fixed input and known expected output. We cross each function with a flexible and an exact contract. We replay archived Qwen2.5-Coder-0.5B-Instruct outputs (Q4_K_M) #box[\[5\]], generated greedily with llama-cpp-python 0.3.16, a forced assert prefix and a 48-token limit. The first setting shows a non-null starting test. An exploratory repeat omits that line. All other prompt content is paired between settings. Each has 40 contract cases and four completions per case.

The default order is control (code and rule), raw (also a representation edit and request to kill it), reminder (also prioritize the rule), and guided (explicit comparison idiom). These are four candidates available to every selector. The raw and control rows below use one candidate each for context. An interpreter evaluates only the assertion predicate. A direct call on the specified input uses the probed output. A reference failure earns zero detection or complete-case credit. The archive records 42,816 tokens including completions. Replay adds no model calls.

For evaluation we withhold four outputs from the selector per case. Two vary case, order, whitespace or precision in ways distinct from the feedback edit. Two introduce content errors through truncation, insertion, duplication or an out-of-tolerance value. For flexible contracts we count rejected valid outputs and detected content errors. A case succeeds when the reference passes and all four evaluation decisions agree with its contract. Strict cases require rejection of all four. The designers knew these probes from the earlier study. They test transfer within an example, with no claim of independent sampling.

= Results
#caption[*Table 2.* Evaluation by prompt setting and policy. The first three numeric columns cover flexible contracts. The last column includes strict contracts. Lower false rejection and higher detection and success are preferable.]
#table(columns:(1.7fr,1fr,1fr,1fr,1fr),rule,
  [*Candidate or policy*],[*False rejects*\ / 40],[*Errors caught*\ / 40],[*Flex pass*\ / 20],[*All pass*\ / 40],rule,
  table.cell(colspan:5)[_Starting check shown_],
  [Control],[6],[16],[5],[21],
  [Raw feedback],[16],[22],[3],[12],
  [Violations only],[16],[34],[9],[29],
  [Equal weighting],[6],[28],[11],[31],
  [Priority],[12],[34],[11],[31],rule,
  table.cell(colspan:5)[_Starting check hidden_],
  [Control],[30],[40],[5],[25],
  [Raw feedback],[38],[40],[1],[21],
  [Violations only],[30],[40],[5],[25],
  [Equal weighting],[30],[40],[5],[25],
  [Priority],[30],[40],[5],[25],rule)
*RQ1.* In the first setting priority selection changed the chosen candidate on two flexible tasks, positives and odd_digits. Each switched from literal list equality to sorted comparison. Together they account for the four fewer false rejections. Equal weighting also selected non-null checks on factors, words and address. Each missed both content errors, explaining the six lost detections.

The control candidate alone met all four evaluation criteria on five flexible cases. A low false rejection count can therefore coexist with weak detection. For example, a non-null check accepts both a reversed list and a list missing one item. Accepting a missing item suffices to fail the case.

#pagebreak()
== Sensitivity and shipping replay
*RQ2.* With the starting test hidden, every selector detected all 40 flexible content errors and rejected 30 allowed outputs in the default order. We permuted the common tie order in all 24 ways, keeping that order fixed across functions. With the starting test shown, priority gained zero to three complete cases over violations alone, tying in eight orders. With the test hidden, the gain was zero in twelve orders and four in twelve. These deterministic permutations assess sensitivity to ties. They are dependent reanalyses of the same candidates.

#caption[*Table 3.* Source-level shipping replay. The same edits guide and score the repair.]
#table(columns:(1.6fr,1fr,1.3fr,1.5fr),rule,
  [*Suite*],[*Tests*],[*Violations caught*],[*Valid edits rejected*],rule,
  [Original feedback suite],[17],[5 / 10],[1 / 1],
  [SRS-based repair],[21],[10 / 10],[0 / 1],rule)
The five added tests cover fractional weight and distance, express pricing on heavy and long-distance orders, and the discount after express pricing. For MEM-2, 8 kg over 200 km costs EUR 9 before express, EUR 13.50 after express and EUR 11.50 after discount. Omitting the discount yields EUR 13.50. The repaired suite catches the omission and accepts a rephrased validation message.

= Discussion and threats to validity
The extra signal helps only when the candidate pool contains a suitable alternative. In the initial pool, two guided order assertions could preserve multiplicities without requiring a fixed sequence. A broader pool or an explicit comparator template may outperform selection. For these simple contracts, direct comparison templates satisfy all 40 cases. The pilot measures selection behavior given existing candidates. It cannot establish an economic advantage over templates.

Several design choices limit generalization. The authors supplied both the rules and the feedback edits. Reference checks establish only the listed examples. The shipping edits target known gaps, and the repaired suite was scored in sample. Output-level probes do not test input generation, control flow or historical bugs. The numeric probes omit the tolerance boundary. The 20 functions share four patterns and one small model. We report descriptive counts because treating each probe as an independent sample would exaggerate precision. Both the priority weight and the hidden-test setting are exploratory.

= Conclusion
In one prompt setting, prioritizing detection and then considering permitted changes prevented four false rejections without losing content detections. The default-order repeat tied. The evidence supports reporting both outcomes and evaluating candidate availability when studying requirements-driven mutation feedback.

#text(size:9.5pt)[*Artifacts and disclosure.* Team 1 used OpenAI Codex to author the SRS, implement the experiments, analyze outputs and draft the paper. The repository contains archived candidate logs, prompts, tests and decision records. #link("https://github.com/cuong1405/mutation-feedback-demo")[github.com/cuong1405/mutation-feedback-demo]]
#v(3pt)
#text(size:12pt,weight:"bold")[References]
#block[
#set text(size:9pt)
#set par(leading:0.34em,spacing:0.38em)
\[1\] A. Moradi Dakhel et al. Effective Test Generation Using Pre-trained Large Language Models and Mutation Testing. 2023. #link("https://arxiv.org/abs/2308.16557")[arXiv:2308.16557].

\[2\] C. Foster et al. Mutation-Guided LLM-based Test Generation at Meta. 2025. #link("https://arxiv.org/abs/2501.12862")[arXiv:2501.12862].

\[3\] K. Egashira et al. TestSuiteBench: Coding Agents Struggle to Generate Strong Test Suites from Specifications. 2026. #link("https://arxiv.org/abs/2610.13065")[arXiv:2610.13065].

\[4\] A. Aggarwal and Y. Hu. Spec-Test Coverage Gap: Detecting Overspecified Tests in SWE-Bench-Style Benchmarks. 2026. #link("https://arxiv.org/abs/2611.31839")[arXiv:2611.31839].

\[5\] Qwen. #link("https://huggingface.co/Qwen/Qwen2.5-Coder-0.5B-Instruct-GGUF/tree/ebb2015119c907b064c512bf053e945850b5875f")[Qwen2.5-Coder-0.5B-Instruct-GGUF]. Revision ebb2015.
]
