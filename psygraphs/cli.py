"""
Command-Line Interface for PsyGraphs

Provides commands for:
- Generating synthetic conversation data
- Analyzing transcripts with structural and semantic graphs
- Comparing metrics across disorders
- Visualizing results

Usage:
    python -m psygraphs generate --disorder schizophrenia --count 5
    python -m psygraphs analyze --input data/dialogue/ --output results/dialogue/
    python -m psygraphs compare --input results/analysis.json
    python -m psygraphs structural --text "sample text"
"""

import argparse
import json
import os
import sys
import time
from pathlib import Path


def cmd_generate(args):
    """Generate synthetic conversation or monologue data."""
    from psygraphs.synthetic import (
        SchizophreniaGenerator,
        ManiaGenerator,
        DepressionGenerator,
        generate_dream_reports,
        generate_picture_descriptions,
    )
    
    conversation_generators = {
        'schizophrenia': SchizophreniaGenerator,
        'mania': ManiaGenerator,
        'depression': DepressionGenerator,
    }
    
    disorder = args.disorder.lower()
    if disorder not in conversation_generators:
        print(f"Unknown disorder: {disorder}")
        print(f"Available: {', '.join(conversation_generators.keys())}")
        return 1
    
    data_type = getattr(args, 'type', 'conversation')
    
    # Create output directory
    output_dir = Path(args.output)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    if data_type == 'conversation':
        print(f"Generating {args.count} {disorder} conversations...")
        generator = conversation_generators[disorder]()
        samples = generator.generate_batch(
            count=args.count,
            name_prefix=f"{disorder}",
        )
        output_file = output_dir / f"{disorder}.json"
        type_label = "conversations"
        
    elif data_type == 'dream_report':
        print(f"Generating {args.count} {disorder} dream reports...")
        samples = generate_dream_reports(
            disorder=disorder,
            count=args.count,
            name_prefix=f"{disorder}_dream",
        )
        output_file = output_dir / f"{disorder}_dream_reports.json"
        type_label = "dream reports"
        
    elif data_type == 'picture_description':
        print(f"Generating {args.count} {disorder} picture descriptions...")
        samples = generate_picture_descriptions(
            disorder=disorder,
            count=args.count,
            name_prefix=f"{disorder}_picture",
        )
        output_file = output_dir / f"{disorder}_picture_descriptions.json"
        type_label = "picture descriptions"
    else:
        print(f"Unknown data type: {data_type}")
        return 1
    
    # Save as JSON
    with open(output_file, 'w') as f:
        json.dump([s.to_dict() for s in samples], f, indent=2)
    
    print(f"Generated {len(samples)} {type_label}")
    print(f"Saved to: {output_file}")
    
    # Print sample
    if args.verbose and samples:
        print(f"\nSample {type_label[:-1]}:")
        print("-" * 50)
        sample = samples[0]
        print(f"Name: {sample.name}")
        print(f"Diagnosis: {sample.diagnosis}")
        print(f"Structural signature: {sample.structural_signature}")
        if hasattr(sample, 'data_type'):
            print(f"Data type: {sample.data_type}")
        print(f"\nContent (first 500 chars):")
        print(sample.content[:500])
    
    return 0


def cmd_analyze(args):
    """Analyze conversations/monologues with structural and semantic graphs."""
    from psygraphs.analysis import (
        analyze_conversation,
        compare_disorders,
        print_comparison_table,
        export_analysis,
    )
    from psygraphs.structural.speech_graph import SpeechGraphConfig
    from psygraphs.utils.detect_mode import detect_data_mode, get_content_type_hint
    
    # Load conversations/monologues
    input_path = Path(args.input)
    samples = []
    
    if input_path.is_file():
        # Single JSON file
        with open(input_path) as f:
            data = json.load(f)
            if isinstance(data, list):
                samples = data
            else:
                samples = [data]
    elif input_path.is_dir():
        # Directory of JSON files
        for json_file in input_path.glob("*.json"):
            with open(json_file) as f:
                data = json.load(f)
                if isinstance(data, list):
                    samples.extend(data)
                else:
                    samples.append(data)
    else:
        print(f"Input not found: {input_path}")
        return 1
    
    if not samples:
        print("No samples found")
        return 1
    
    # Get mode setting
    mode_setting = getattr(args, 'mode', 'auto')
    
    print(f"Analyzing {len(samples)} samples...")
    print(f"  Mode: {mode_setting}")
    if not args.structural_only:
        # Check which provider will be used
        from psygraphs.semantic.extractor import GROQ_API_KEY
        provider = "Groq" if GROQ_API_KEY else "Ollama (local)"
        print(f"  LLM Provider: {provider}")
    print()
    
    # Analyze each sample
    results = []
    for i, conv in enumerate(samples):
        name = conv.get('name', f'sample_{i}')
        content = conv.get('content', '')
        
        # Determine mode for this sample
        if mode_setting == 'auto':
            detected_mode = detect_data_mode(content)
            content_type = get_content_type_hint(content) if detected_mode == 'monologue' else None
        elif mode_setting == 'monologue':
            detected_mode = 'monologue'
            content_type = conv.get('data_type', get_content_type_hint(content))
        else:
            detected_mode = 'conversation'
            content_type = None
        
        mode_indicator = f"[{detected_mode}]" if mode_setting == 'auto' else ""
        print(f"  [{i+1}/{len(samples)}] {name} {mode_indicator}")
        
        # Build structural config based on detected mode
        if detected_mode == 'monologue':
            # No speaker exclusion for monologues
            struct_config = SpeechGraphConfig(
                lemmatize=getattr(args, 'lemmatize', False),
                retain_interjections=not getattr(args, 'no_retain_interjections', False),
                remove_stopwords=getattr(args, 'remove_stopwords', False),
                exclude_speakers=[],  # No speaker exclusion for monologues
            )
        else:
            # Conversation mode: exclude clinician speakers
            struct_config = SpeechGraphConfig(
                lemmatize=getattr(args, 'lemmatize', False),
                retain_interjections=not getattr(args, 'no_retain_interjections', False),
                remove_stopwords=getattr(args, 'remove_stopwords', False),
                exclude_speakers=[
                    "Dr.", "Doctor", "Interviewer", "Clinician",
                    "Therapist", "Todd Grande", "Dr. Todd Grande", "Dr. Williams",
                ],
            )
        
        try:
            metrics = analyze_conversation(
                conv,
                extract_semantic=not args.structural_only,
                windowed=getattr(args, 'windowed', False),
                window_size=getattr(args, 'window_size', 30),
                step_size=getattr(args, 'window_step', 1),
                config=struct_config,
                mode=detected_mode,
                content_type=content_type or "speech sample",
            )
            results.append(metrics)
            
            # Show provider info if semantic extraction was done
            if not args.structural_only and metrics.llm_provider:
                provider_display = f"{metrics.llm_provider.upper()}"
                if metrics.llm_model:
                    provider_display += f" ({metrics.llm_model})"
                print(f"    ✓ Using {provider_display}")
                
                # Rate limit delay for Groq API (12k tokens/min limit on free tier)
                # Need ~15s between requests to stay under limit
                if metrics.llm_provider == "groq" and i < len(samples) - 1:
                    time.sleep(15)  # Wait 15 seconds between requests
                    
        except Exception as e:
            print(f"    Error: {e}")
    
    # Compare disorders
    print("\n")
    
    # Show provider summary if semantic extraction was used
    if not args.structural_only:
        providers_used = set()
        for r in results:
            if r.llm_provider:
                providers_used.add(f"{r.llm_provider.upper()}" + (f" ({r.llm_model})" if r.llm_model else ""))
        if providers_used:
            print("=" * 90)
            print(f"  LLM PROVIDER USED: {', '.join(sorted(providers_used))}")
            print("=" * 90)
            print()
    
    summaries = compare_disorders(results)
    print_comparison_table(summaries)
    
    # Export results
    if args.output:
        output_path = Path(args.output)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        export_analysis(results, str(output_path))
        print(f"\nResults exported to: {output_path}")
    
    # Store to Neo4j if requested (uses stored extraction from results)
    if getattr(args, 'neo4j', False) and not args.structural_only:
        print("\nStoring to Neo4j (clearing previous data)...")
        # Build extraction data from results
        conv_with_extraction = []
        for r, conv in zip(results, conversations):
            c = dict(conv)
            if r.extraction_data:
                c['extraction'] = r.extraction_data
            conv_with_extraction.append(c)
        _store_results_to_neo4j(conv_with_extraction)
        print("\nNeo4j updated! Open http://localhost:7474 to visualize.")
    elif getattr(args, 'neo4j', False) and args.structural_only:
        print("\nWarning: --neo4j requires semantic extraction. Remove --structural-only to use.")
    
    return 0


def cmd_structural(args):
    """Analyze structural metrics for a single text."""
    from psygraphs.structural.speech_graph import (
        build_speech_graph,
        build_speech_graph_windowed,
        SpeechGraphConfig,
    )
    from psygraphs.structural.metrics import (
        compute_structural_metrics,
        compute_windowed_metrics,
        summarize_windowed_metrics,
    )
    
    struct_config = SpeechGraphConfig(
        lemmatize=getattr(args, 'lemmatize', False),
        retain_interjections=not getattr(args, 'no_retain_interjections', False),
        remove_stopwords=getattr(args, 'remove_stopwords', False),
    )
    
    if args.file:
        with open(args.file) as f:
            text = f.read()
    else:
        text = args.text
    
    if not text:
        print("No text provided. Use --text or --file")
        return 1
    
    windowed = getattr(args, 'windowed', False)
    window_size = getattr(args, 'window_size', 30)
    step_size = getattr(args, 'window_step', 1)
    
    print("Building speech graph...")
    graph = build_speech_graph(text, config=struct_config)
    
    print("Computing metrics...")
    metrics = compute_structural_metrics(graph)
    
    windowed_summary = None
    if windowed and metrics.word_count >= window_size:
        print("Computing windowed metrics...")
        windowed_graphs = build_speech_graph_windowed(
            text, window_size=window_size, step_size=step_size, config=struct_config
        )
        if windowed_graphs:
            windowed_metrics_list = compute_windowed_metrics(windowed_graphs)
            windowed_summary = summarize_windowed_metrics(windowed_metrics_list)
    
    print("\n" + "=" * 50)
    print("  STRUCTURAL SPEECH GRAPH METRICS")
    print("=" * 50)
    
    print(f"""
Basic Counts:
  Words processed: {metrics.word_count}
  Unique words (nodes): {metrics.nodes}
  Transitions (edges): {metrics.edges}

Connectivity:
  LCC (Largest Connected Component): {metrics.lcc} ({metrics.lcc_ratio:.1%})
  LSC (Largest Strongly Connected): {metrics.lsc} ({metrics.lsc_ratio:.1%})
  Weak components: {metrics.num_components}
  Strong components: {metrics.num_strong_components}

Recurrence (Loops):
  2-node loops (L2): {metrics.l2} ({metrics.l2_ratio:.3f})
  3-node loops (L3): {metrics.l3} ({metrics.l3_ratio:.3f})

Density:
  Edge density: {metrics.density:.4f}
  Avg in-degree: {metrics.avg_in_degree:.2f}
  Avg out-degree: {metrics.avg_out_degree:.2f}

Modularity:
  Louvain modularity: {metrics.modularity:.4f}

Note: For fragmentation assessment, use LCC_ratio and LSC_ratio directly.
      For recurrence assessment, use L2_ratio, L3_ratio, and LSC_ratio directly.
""")
    
    if windowed_summary:
        print("Windowed summary (mean / std / min / max):")
        for k, v in windowed_summary.items():
            if isinstance(v, dict) and 'mean' in v and v['mean'] is not None:
                print(f"  {k}: {v['mean']:.4f} / {v.get('std') or 0:.4f} / {v.get('min') or 0:.4f} / {v.get('max') or 0:.4f}")
    
    if args.output:
        out = metrics.to_dict()
        if windowed_summary is not None:
            rounded_ws = {}
            for k, v in windowed_summary.items():
                if isinstance(v, dict):
                    rounded_ws[k] = {
                        kk: round(vv, 4) if isinstance(vv, (int, float)) and vv is not None else vv
                        for kk, vv in v.items()
                    }
                else:
                    rounded_ws[k] = v
            out['windowed_summary'] = rounded_ws
        with open(args.output, 'w') as f:
            json.dump(out, f, indent=2)
        print(f"Metrics saved to: {args.output}")
    
    return 0


def cmd_compare(args):
    """Compare previously analyzed results."""
    from psygraphs.analysis import (
        CombinedMetrics,
        compare_disorders,
        print_comparison_table,
    )
    
    # Load results
    with open(args.input) as f:
        data = json.load(f)
    
    # Reconstruct CombinedMetrics
    conversations = data.get('conversations', data)
    if not isinstance(conversations, list):
        conversations = [conversations]
    
    results = []
    for conv_data in conversations:
        metrics = CombinedMetrics(
            name=conv_data.get('name', 'unknown'),
            diagnosis=conv_data.get('diagnosis', ''),
        )
        
        # Load structural metrics
        struct = conv_data.get('structural', {})
        for key, value in struct.items():
            if hasattr(metrics.structural, key):
                setattr(metrics.structural, key, value)
        
        # Load semantic metrics
        sem = conv_data.get('semantic', {})
        for key, value in sem.items():
            if hasattr(metrics.semantic, key):
                setattr(metrics.semantic, key, value)
        
        # Load clinical indicators
        indicators = conv_data.get('clinical_indicators', {})
        metrics.clinical_content_ratio = indicators.get('clinical_content_ratio', 0)
        
        if 'windowed_summary' in conv_data:
            metrics.windowed_summary = conv_data['windowed_summary']
        
        results.append(metrics)
    
    # Compare and display
    summaries = compare_disorders(results)
    print_comparison_table(summaries)
    
    return 0


def cmd_visualize(args):
    """Visualize analysis: metrics chart, summary report, optional speech graphs."""
    from pathlib import Path
    
    from psygraphs.analysis import (
        CombinedMetrics,
        compare_disorders,
        print_comparison_table,
    )
    from psygraphs.analysis.visualize import (
        visualize_metrics_summary,
        write_summary_report,
        visualize_speech_graph,
        visualize_comparison,
    )
    
    analysis_path = Path(args.analysis)
    if not analysis_path.is_file():
        print(f"Analysis file not found: {analysis_path}")
        return 1
    
    with open(analysis_path) as f:
        data = json.load(f)
    
    conv_data_list = data.get("conversations", data)
    if not isinstance(conv_data_list, list):
        conv_data_list = [conv_data_list]
    
    results = []
    for c in conv_data_list:
        m = CombinedMetrics(
            name=c.get("name", "unknown"),
            diagnosis=c.get("diagnosis", ""),
        )
        for k, v in c.get("structural", {}).items():
            if hasattr(m.structural, k):
                setattr(m.structural, k, v)
        for k, v in c.get("semantic", {}).items():
            if hasattr(m.semantic, k):
                setattr(m.semantic, k, v)
        ind = c.get("clinical_indicators", {})
        m.clinical_content_ratio = ind.get("clinical_content_ratio", 0)
        if "windowed_summary" in c:
            m.windowed_summary = c["windowed_summary"]
        results.append(m)
    
    summaries = compare_disorders(results)
    out_dir = Path(args.output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    
    generated = []
    
    metrics_png = out_dir / "disorder_metrics_summary.png"
    visualize_metrics_summary(summaries, str(metrics_png))
    generated.append(metrics_png.name)
    
    convs_by_name = {}
    if getattr(args, "conversations", None):
        cp = Path(args.conversations)
        raw = []
        if cp.is_file():
            with open(cp) as f:
                d = json.load(f)
            raw = d if isinstance(d, list) else [d]
        elif cp.is_dir():
            for jf in sorted(cp.glob("*.json")):
                with open(jf) as f:
                    d = json.load(f)
                raw.extend(d if isinstance(d, list) else [d])
        for c in raw:
            name = c.get("name") or c.get("id")
            if name and c.get("content"):
                convs_by_name[name] = c
    
    if convs_by_name:
        from psygraphs.utils.detect_mode import detect_data_mode
        
        matched = []
        for m in results:
            c = convs_by_name.get(m.name)
            if not c:
                continue
            matched.append(c)
            
            # Detect if monologue - don't exclude clinician for monologue data
            content = c.get("content", "")
            is_monologue = detect_data_mode(content) == "monologue"
            
            png = out_dir / f"{m.name}_speech_graph.png"
            visualize_speech_graph(
                content,
                title=f"{m.name} — {m.diagnosis}",
                output_path=str(png),
                exclude_clinician=not is_monologue,  # False for monologue
            )
            generated.append(png.name)
        if matched:
            grid_png = out_dir / "disorder_comparison.png"
            visualize_comparison(matched, str(grid_png))
            generated.append(grid_png.name)
    
    report_md = out_dir / "analysis_summary.md"
    generated.append(report_md.name)
    write_summary_report(
        summaries,
        str(report_md),
        analysis_path=str(analysis_path),
        generated_files=generated,
        conversation_count=len(results),
    )
    
    print_comparison_table(summaries)
    print(f"\nOutputs: {out_dir}")
    print(f"  {report_md.name}")
    print(f"  {metrics_png.name}")
    for g in generated:
        if g not in (report_md.name, metrics_png.name):
            print(f"  {g}")
    
    # Store to Neo4j if requested
    if getattr(args, 'neo4j', False):
        print("\nStoring to Neo4j (clearing previous data)...")
        _store_results_to_neo4j(conv_data_list)
        print("\nNeo4j updated! Open http://localhost:7474 to visualize.")
    
    return 0


def _store_results_to_neo4j(conv_data_list: list[dict]):
    """Store extraction results from analysis output to Neo4j."""
    from psygraphs.semantic.neo4j_store import Neo4jStore
    from psygraphs.semantic.extractor import (
        ExtractionResult, Entity, Relationship, Participant
    )
    
    with Neo4jStore() as store:
        # Clear all previous data
        print("  Clearing existing data...")
        store.clear_all()
        
        stored = 0
        for conv in conv_data_list:
            name = conv.get('name', 'unknown')
            diagnosis = conv.get('diagnosis', '')
            extraction_data = conv.get('extraction')
            
            if not extraction_data:
                print(f"  [{name}] No extraction data - skipping")
                continue
            
            # Reconstruct ExtractionResult from stored data
            extraction = ExtractionResult()
            
            # Participants
            for p in extraction_data.get('participants', []):
                extraction.participants.append(Participant(
                    role=p.get('role', ''),
                    name=p.get('name', ''),
                ))
            
            # Clinical entities
            for e in extraction_data.get('clinical_entities', []):
                extraction.clinical_entities.append(Entity(
                    name=e.get('name', ''),
                    type=e.get('type', ''),
                    category='clinical',
                    speaker=e.get('speaker', ''),
                    context=e.get('context', 'MENTIONS'),
                ))
            
            # Semantic entities
            for e in extraction_data.get('semantic_entities', []):
                extraction.semantic_entities.append(Entity(
                    name=e.get('name', ''),
                    type=e.get('type', ''),
                    category='semantic',
                    speaker=e.get('speaker', ''),
                    context=e.get('context', 'MENTIONS'),
                ))
            
            # Relationships
            for r in extraction_data.get('relationships', []):
                extraction.relationships.append(Relationship(
                    from_entity=r.get('from', ''),
                    to_entity=r.get('to', ''),
                    rel_type=r.get('type', 'RELATES_TO'),
                    description=r.get('description', ''),
                    speaker=r.get('speaker', ''),
                ))
            
            # Store in Neo4j
            result = store.store_extraction(
                episode_name=name,
                diagnosis=diagnosis,
                extraction=extraction,
                clear_existing=False,  # Already cleared all
            )
            
            if result.success:
                print(f"  [{name}] {result.clinical_count} clinical, {result.semantic_count} semantic entities")
                stored += 1
            else:
                print(f"  [{name}] Error: {result.error}")
        
        # Summary
        stats = store.get_all_stats()
        print(f"\n  Neo4j Summary:")
        print(f"    Episodes: {stats['episodes']}")
        print(f"    Speakers: {stats['speakers']}")
        print(f"    Entities: {stats['total_entities']} ({stats['clinical_entities']} clinical, {stats['semantic_entities']} semantic)")
        print(f"    Patient reported: {stats['patient_reported_symptoms']}")
        print(f"    Patient denied: {stats['patient_denied_symptoms']}")
        print(f"    Doctor inquired: {stats['doctor_inquired']}")


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        prog="psygraphs",
        description="Mental Health Conversation Analysis using Knowledge Graphs",
    )
    
    subparsers = parser.add_subparsers(dest="command", help="Commands")
    
    # Generate command
    gen_parser = subparsers.add_parser(
        "generate",
        help="Generate synthetic conversation or monologue data",
    )
    gen_parser.add_argument(
        "--disorder", "-d",
        required=True,
        choices=["schizophrenia", "mania", "depression"],
        help="Disorder type to generate",
    )
    gen_parser.add_argument(
        "--type", "-t",
        choices=["conversation", "dream_report", "picture_description"],
        default="conversation",
        help="Type of data to generate (default: conversation)",
    )
    gen_parser.add_argument(
        "--count", "-n",
        type=int,
        default=5,
        help="Number of samples to generate",
    )
    gen_parser.add_argument(
        "--output", "-o",
        default="data/dialogue",
        help="Output directory",
    )
    gen_parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Print sample output",
    )
    gen_parser.set_defaults(func=cmd_generate)
    
    # Analyze command
    analyze_parser = subparsers.add_parser(
        "analyze",
        help="Analyze conversations/monologues with structural and semantic graphs",
    )
    analyze_parser.add_argument(
        "--input", "-i",
        required=True,
        help="Input file or directory of JSON samples",
    )
    analyze_parser.add_argument(
        "--output", "-o",
        help="Output JSON file for results",
    )
    analyze_parser.add_argument(
        "--mode", "-m",
        choices=["auto", "conversation", "monologue"],
        default="auto",
        help="Analysis mode: auto-detect, force conversation, or force monologue (default: auto)",
    )
    analyze_parser.add_argument(
        "--structural-only",
        action="store_true",
        help="Only compute structural metrics (faster, no LLM needed)",
    )
    analyze_parser.add_argument(
        "--windowed",
        action="store_true",
        help="Compute windowed structural metrics (time-series summary)",
    )
    analyze_parser.add_argument(
        "--window-size",
        type=int,
        default=30,
        help="Words per window when --windowed (default: 30)",
    )
    analyze_parser.add_argument(
        "--window-step",
        type=int,
        default=1,
        help="Word step between windows when --windowed (default: 1)",
    )
    analyze_parser.add_argument(
        "--lemmatize",
        action="store_true",
        help="Lemmatize words (e.g. running -> run)",
    )
    analyze_parser.add_argument(
        "--no-retain-interjections",
        action="store_true",
        help="Filter uh/um/hmm etc. (default: retain, per psychiatric convention)",
    )
    analyze_parser.add_argument(
        "--remove-stopwords",
        action="store_true",
        help="Remove stopwords from structural analysis",
    )
    analyze_parser.add_argument(
        "--neo4j",
        action="store_true",
        help="Store results in Neo4j (clears previous data first)",
    )
    analyze_parser.set_defaults(func=cmd_analyze)
    
    # Structural command
    struct_parser = subparsers.add_parser(
        "structural",
        help="Analyze structural metrics for a single text",
    )
    struct_parser.add_argument(
        "--text", "-t",
        help="Text to analyze",
    )
    struct_parser.add_argument(
        "--file", "-f",
        help="File containing text to analyze",
    )
    struct_parser.add_argument(
        "--output", "-o",
        help="Output JSON file for metrics",
    )
    struct_parser.add_argument(
        "--windowed",
        action="store_true",
        help="Compute windowed structural metrics (time-series summary)",
    )
    struct_parser.add_argument(
        "--window-size",
        type=int,
        default=30,
        help="Words per window when --windowed (default: 30)",
    )
    struct_parser.add_argument(
        "--window-step",
        type=int,
        default=1,
        help="Word step between windows when --windowed (default: 1)",
    )
    struct_parser.add_argument(
        "--lemmatize",
        action="store_true",
        help="Lemmatize words (e.g. running -> run)",
    )
    struct_parser.add_argument(
        "--no-retain-interjections",
        action="store_true",
        help="Filter uh/um/hmm etc. (default: retain)",
    )
    struct_parser.add_argument(
        "--remove-stopwords",
        action="store_true",
        help="Remove stopwords from structural analysis",
    )
    struct_parser.set_defaults(func=cmd_structural)
    
    # Compare command
    compare_parser = subparsers.add_parser(
        "compare",
        help="Compare previously analyzed results",
    )
    compare_parser.add_argument(
        "--input", "-i",
        required=True,
        help="Input JSON file with analysis results",
    )
    compare_parser.set_defaults(func=cmd_compare)
    
    # Visualize command
    viz_parser = subparsers.add_parser(
        "visualize",
        help="Visualize analysis: metrics chart, summary report, optional speech graphs",
    )
    viz_parser.add_argument(
        "--analysis", "-a",
        required=True,
        help="Analysis JSON file (from psygraphs analyze --output)",
    )
    viz_parser.add_argument(
        "--conversations", "-c",
        help="Raw conversation JSON/dir (for speech graphs; must have 'content')",
    )
    viz_parser.add_argument(
        "--output-dir", "-o",
        default="results",
        help="Output directory for charts and report (default: results)",
    )
    viz_parser.add_argument(
        "--neo4j",
        action="store_true",
        help="Store extraction results in Neo4j (clears previous data first)",
    )
    viz_parser.set_defaults(func=cmd_visualize)
    
    # Parse and execute
    args = parser.parse_args()
    
    if args.command is None:
        parser.print_help()
        return 0
    
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
