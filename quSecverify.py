#!/usr/bin/env python3
"""
QuSecVerify: Automated Verification Framework for Quantum Cybersecurity Software

Main entry point for the framework.
"""

import os
import sys
import json
import click
import logging
from pathlib import Path
from datetime import datetime
from typing import Optional, Dict, Any

from modules.smt_verification.verifier import SMTVerifier
from modules.mutation_testing.engine import MutationEngine
from modules.statistical_testing.analyzer import StatisticalAnalyzer
from modules.core.qram_translator import QRAMTranslator
from modules.core.report_generator import ReportGenerator
from utils.logger import setup_logger
from utils.config import Config

__version__ = "1.0.0"

logger = setup_logger(__name__)


class QuSecVerify:
    """Main QuSecVerify framework orchestrator."""
    
    def __init__(self, config: Config):
        self.config = config
        self.translator = QRAMTranslator()
        self.smt_verifier = SMTVerifier(config)
        self.mutation_engine = MutationEngine(config)
        self.statistical_analyzer = StatisticalAnalyzer(config)
        self.report_generator = ReportGenerator(config)
        
    def verify_program(self, 
                      program_path: str,
                      spec_path: Optional[str] = None,
                      test_suite_path: Optional[str] = None,
                      modules: list = None) -> Dict[str, Any]:
        """
        Verify a quantum program using selected modules.
        
        Args:
            program_path: Path to quantum program (Silq/Q#/Qiskit)
            spec_path: Path to specification file
            test_suite_path: Path to test suite
            modules: List of modules to run ['smt', 'mutation', 'statistical']
            
        Returns:
            Dict containing verification results from all modules
        """
        logger.info(f"Starting verification of {program_path}")
        
        if modules is None:
            modules = ['smt', 'mutation', 'statistical']
        
        results = {
            'program': program_path,
            'timestamp': datetime.now().isoformat(),
            'config': self.config.to_dict(),
            'modules': {}
        }
        
        # Step 1: Translate to QRAM intermediate representation
        logger.info("Translating program to QRAM...")
        try:
            qram_program = self.translator.translate(program_path)
            results['qram_translation'] = {'status': 'success'}
        except Exception as e:
            logger.error(f"QRAM translation failed: {e}")
            results['qram_translation'] = {'status': 'failed', 'error': str(e)}
            return results
        
        # Step 2: Run SMT-Based Formal Verification
        if 'smt' in modules:
            logger.info("Running SMT-based formal verification...")
            try:
                smt_results = self.smt_verifier.verify(qram_program, spec_path)
                results['modules']['smt'] = smt_results
                logger.info(f"SMT verification completed: {smt_results['status']}")
            except Exception as e:
                logger.error(f"SMT verification error: {e}")
                results['modules']['smt'] = {'status': 'error', 'message': str(e)}
        
        # Step 3: Run Security-Aware Mutation Testing
        if 'mutation' in modules:
            logger.info("Running mutation testing...")
            try:
                mutation_results = self.mutation_engine.run(
                    qram_program, 
                    test_suite_path
                )
                results['modules']['mutation'] = mutation_results
                logger.info(f"Mutation testing completed: score={mutation_results.get('mutation_score', 'N/A')}")
            except Exception as e:
                logger.error(f"Mutation testing error: {e}")
                results['modules']['mutation'] = {'status': 'error', 'message': str(e)}
        
        # Step 4: Run Statistical Assertion Testing
        if 'statistical' in modules:
            logger.info("Running statistical assertion testing...")
            try:
                statistical_results = self.statistical_analyzer.analyze(
                    qram_program,
                    spec_path
                )
                results['modules']['statistical'] = statistical_results
                logger.info(f"Statistical testing completed: {statistical_results['status']}")
            except Exception as e:
                logger.error(f"Statistical testing error: {e}")
                results['modules']['statistical'] = {'status': 'error', 'message': str(e)}
        
        # Step 5: Generate comprehensive report
        logger.info("Generating verification report...")
        report_path = self.report_generator.generate(results)
        results['report_path'] = report_path
        
        logger.info(f"Verification complete. Report saved to {report_path}")
        return results


@click.group()
@click.version_option(version=__version__)
def cli():
    """QuSecVerify - Quantum Security Software Verification Framework"""
    pass


@cli.command()
@click.argument('program', type=click.Path(exists=True))
@click.option('--spec', '-s', type=click.Path(exists=True), help='Specification file')
@click.option('--tests', '-t', type=click.Path(exists=True), help='Test suite directory')
@click.option('--config', '-c', type=click.Path(exists=True), help='Configuration file')
@click.option('--modules', '-m', multiple=True, 
              type=click.Choice(['smt', 'mutation', 'statistical']),
              help='Modules to run (can specify multiple)')
@click.option('--output', '-o', type=click.Path(), help='Output directory for results')
@click.option('--verbose', '-v', is_flag=True, help='Verbose output')
def verify(program, spec, tests, config, modules, output, verbose):
    """Verify a quantum security program."""
    
    # Load configuration
    if config:
        cfg = Config.from_file(config)
    else:
        cfg = Config()
    
    if verbose:
        cfg.log_level = 'DEBUG'
    
    if output:
        cfg.output_dir = output
    
    # Initialize framework
    framework = QuSecVerify(cfg)
    
    # Run verification
    modules_list = list(modules) if modules else None
    results = framework.verify_program(program, spec, tests, modules_list)
    
    # Print summary
    click.echo("\n" + "="*60)
    click.echo("QuSecVerify - Verification Results Summary")
    click.echo("="*60)
    click.echo(f"Program: {program}")
    click.echo(f"Timestamp: {results['timestamp']}")
    click.echo()
    
    for module_name, module_results in results.get('modules', {}).items():
        click.echo(f"{module_name.upper()} Module:")
        if module_results.get('status') == 'error':
            click.echo(f"  Status: ERROR - {module_results.get('message')}")
        else:
            click.echo(f"  Status: {module_results.get('status', 'N/A')}")
            if module_name == 'mutation':
                click.echo(f"  Mutation Score: {module_results.get('mutation_score', 'N/A')}%")
                click.echo(f"  Faults Detected: {module_results.get('killed_mutants', 0)}/{module_results.get('total_mutants', 0)}")
            elif module_name == 'smt':
                click.echo(f"  Properties Verified: {module_results.get('verified_properties', 0)}")
                click.echo(f"  Counterexamples: {module_results.get('counterexamples', 0)}")
            elif module_name == 'statistical':
                click.echo(f"  Tests Passed: {module_results.get('tests_passed', 0)}/{module_results.get('total_tests', 0)}")
        click.echo()
    
    click.echo(f"Full report: {results.get('report_path', 'N/A')}")
    click.echo("="*60)


@cli.command()
@click.argument('benchmark', type=click.Choice(['bb84', 'qsvm', 'qbft', 'all']))
@click.option('--output', '-o', type=click.Path(), help='Output directory')
def benchmark(benchmark, output):
    """Run benchmark case studies."""
    from benchmarks import run_benchmark
    
    click.echo(f"Running {benchmark} benchmark...")
    results = run_benchmark(benchmark, output)
    click.echo(f"Benchmark complete. Results: {results}")


@cli.command()
def info():
    """Display framework information."""
    click.echo(f"QuSecVerify v{__version__}")
    click.echo("\nModules:")
    click.echo("  - SMT-Based Formal Verification")
    click.echo("  - Security-Aware Mutation Testing (15 operators)")
    click.echo("  - Statistical Assertion Testing")
    click.echo("\nSupported Languages:")
    click.echo("  - Qiskit")
    click.echo("  - Cirq")
    click.echo("  - Silq (experimental)")
    click.echo("\nCase Studies:")
    click.echo("  - BB84 Quantum Key Distribution")
    click.echo("  - Quantum SVM Intrusion Detection")
    click.echo("  - Quantum Byzantine Fault Tolerance")


if __name__ == '__main__':
    cli()
