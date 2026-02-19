"""
Report Generator for QuSecVerify Framework
Generates comprehensive verification reports in multiple formats.
"""

import json
from pathlib import Path
from datetime import datetime
from typing import Dict, Any
from jinja2 import Template


class ReportGenerator:
    """Generates verification reports."""
    
    HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>QuSecVerify Report - {{ program_name }}</title>
    <style>
        body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; margin: 40px; background: #f5f5f5; }
        .header { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 30px; border-radius: 10px; }
        .header h1 { margin: 0; font-size: 32px; }
        .header .subtitle { opacity: 0.9; margin-top: 10px; }
        .section { background: white; padding: 25px; margin: 20px 0; border-radius: 10px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }
        .section h2 { color: #667eea; border-bottom: 2px solid #667eea; padding-bottom: 10px; }
        .metric { display: inline-block; margin: 15px 20px 15px 0; }
        .metric-label { font-size: 12px; color: #666; text-transform: uppercase; }
        .metric-value { font-size: 28px; font-weight: bold; color: #333; }
        .status-success { color: #28a745; }
        .status-warning { color: #ffc107; }
        .status-error { color: #dc3545; }
        table { width: 100%; border-collapse: collapse; margin: 15px 0; }
        th, td { padding: 12px; text-align: left; border-bottom: 1px solid #ddd; }
        th { background: #667eea; color: white; }
        tr:hover { background: #f8f9fa; }
        .badge { padding: 5px 10px; border-radius: 5px; font-size: 12px; }
        .badge-success { background: #28a745; color: white; }
        .badge-warning { background: #ffc107; color: white; }
        .badge-error { background: #dc3545; color: white; }
        .footer { text-align: center; color: #666; margin-top: 40px; padding: 20px; }
    </style>
</head>
<body>
    <div class="header">
        <h1>🔐 QuSecVerify Verification Report</h1>
        <div class="subtitle">Automated Quantum Security Software Verification</div>
        <div style="margin-top: 15px;">
            <strong>Program:</strong> {{ program_name }}<br>
            <strong>Timestamp:</strong> {{ timestamp }}
        </div>
    </div>
    
    <div class="section">
        <h2>Executive Summary</h2>
        <div class="metric">
            <div class="metric-label">Overall Status</div>
            <div class="metric-value {{ overall_status_class }}">{{ overall_status }}</div>
        </div>
        <div class="metric">
            <div class="metric-label">Modules Run</div>
            <div class="metric-value">{{ modules_count }}</div>
        </div>
        <div class="metric">
            <div class="metric-label">Issues Found</div>
            <div class="metric-value">{{ total_issues }}</div>
        </div>
    </div>
    
    {% if smt_results %}
    <div class="section">
        <h2>SMT-Based Formal Verification</h2>
        <p><strong>Status:</strong> <span class="badge badge-{{ smt_results.status }}">{{ smt_results.status }}</span></p>
        <table>
            <tr>
                <th>Metric</th>
                <th>Value</th>
            </tr>
            <tr>
                <td>Properties Verified</td>
                <td>{{ smt_results.verified_properties }}</td>
            </tr>
            <tr>
                <td>Counterexamples Found</td>
                <td>{{ smt_results.counterexamples }}</td>
            </tr>
            <tr>
                <td>Verification Time</td>
                <td>{{ smt_results.time_seconds }}s</td>
            </tr>
        </table>
    </div>
    {% endif %}
    
    {% if mutation_results %}
    <div class="section">
        <h2>Security-Aware Mutation Testing</h2>
        <p><strong>Status:</strong> <span class="badge badge-{{ mutation_results.status }}">{{ mutation_results.status }}</span></p>
        <div class="metric">
            <div class="metric-label">Mutation Score</div>
            <div class="metric-value">{{ mutation_results.mutation_score }}%</div>
        </div>
        <div class="metric">
            <div class="metric-label">Mutants Killed</div>
            <div class="metric-value">{{ mutation_results.killed_mutants }}/{{ mutation_results.total_mutants }}</div>
        </div>
        <table>
            <tr>
                <th>Operator</th>
                <th>Mutants</th>
                <th>Killed</th>
                <th>Survived</th>
            </tr>
            {% for op in mutation_results.operators %}
            <tr>
                <td>{{ op.name }}</td>
                <td>{{ op.total }}</td>
                <td>{{ op.killed }}</td>
                <td>{{ op.survived }}</td>
            </tr>
            {% endfor %}
        </table>
    </div>
    {% endif %}
    
    {% if statistical_results %}
    <div class="section">
        <h2>Statistical Assertion Testing</h2>
        <p><strong>Status:</strong> <span class="badge badge-{{ statistical_results.status }}">{{ statistical_results.status }}</span></p>
        <table>
            <tr>
                <th>Metric</th>
                <th>Value</th>
            </tr>
            <tr>
                <td>Tests Executed</td>
                <td>{{ statistical_results.total_tests }}</td>
            </tr>
            <tr>
                <td>Tests Passed</td>
                <td>{{ statistical_results.tests_passed }}</td>
            </tr>
            <tr>
                <td>Chi-Square Tests</td>
                <td>{{ statistical_results.chi_square_tests }}</td>
            </tr>
            <tr>
                <td>Significance Level</td>
                <td>α = {{ statistical_results.alpha }}</td>
            </tr>
        </table>
    </div>
    {% endif %}
    
    <div class="footer">
        <p>Generated by QuSecVerify v1.0.0</p>
        <p>Quantum Security Software Verification Framework</p>
    </div>
</body>
</html>
    """
    
    def __init__(self, config):
        self.config = config
        self.output_dir = Path(config.get('output_dir', 'results'))
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def generate(self, results: Dict[str, Any]) -> str:
        """
        Generate verification report.
        
        Args:
            results: Verification results dictionary
            
        Returns:
            Path to generated report file
        """
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        program_name = Path(results['program']).stem
        
        # Determine output format
        report_format = self.config.get('report.format', 'html')
        
        if report_format == 'json':
            report_path = self.output_dir / f'report_{program_name}_{timestamp}.json'
            return self._generate_json_report(results, report_path)
        elif report_format == 'html':
            report_path = self.output_dir / f'report_{program_name}_{timestamp}.html'
            return self._generate_html_report(results, report_path)
        else:
            # Default to JSON
            report_path = self.output_dir / f'report_{program_name}_{timestamp}.json'
            return self._generate_json_report(results, report_path)
    
    def _generate_json_report(self, results: Dict[str, Any], output_path: Path) -> str:
        """Generate JSON report."""
        with open(output_path, 'w') as f:
            json.dump(results, f, indent=2)
        return str(output_path)
    
    def _generate_html_report(self, results: Dict[str, Any], output_path: Path) -> str:
        """Generate HTML report."""
        template = Template(self.HTML_TEMPLATE)
        
        # Prepare template context
        context = {
            'program_name': Path(results['program']).name,
            'timestamp': results['timestamp'],
            'modules_count': len(results.get('modules', {})),
            'overall_status': 'PASS',
            'overall_status_class': 'status-success',
            'total_issues': 0,
        }
        
        # Add module results
        modules = results.get('modules', {})
        
        if 'smt' in modules:
            smt = modules['smt']
            context['smt_results'] = {
                'status': smt.get('status', 'unknown'),
                'verified_properties': smt.get('verified_properties', 0),
                'counterexamples': smt.get('counterexamples', 0),
                'time_seconds': smt.get('time_seconds', 0),
            }
            context['total_issues'] += smt.get('counterexamples', 0)
        
        if 'mutation' in modules:
            mut = modules['mutation']
            context['mutation_results'] = {
                'status': mut.get('status', 'unknown'),
                'mutation_score': mut.get('mutation_score', 0),
                'killed_mutants': mut.get('killed_mutants', 0),
                'total_mutants': mut.get('total_mutants', 0),
                'operators': mut.get('operator_results', []),
            }
            context['total_issues'] += mut.get('total_mutants', 0) - mut.get('killed_mutants', 0)
        
        if 'statistical' in modules:
            stat = modules['statistical']
            context['statistical_results'] = {
                'status': stat.get('status', 'unknown'),
                'total_tests': stat.get('total_tests', 0),
                'tests_passed': stat.get('tests_passed', 0),
                'chi_square_tests': stat.get('chi_square_tests', 0),
                'alpha': stat.get('alpha', 0.05),
            }
            context['total_issues'] += stat.get('total_tests', 0) - stat.get('tests_passed', 0)
        
        # Update overall status
        if context['total_issues'] > 10:
            context['overall_status'] = 'FAIL'
            context['overall_status_class'] = 'status-error'
        elif context['total_issues'] > 0:
            context['overall_status'] = 'WARNING'
            context['overall_status_class'] = 'status-warning'
        
        # Render template
        html_content = template.render(**context)
        
        with open(output_path, 'w') as f:
            f.write(html_content)
        
        return str(output_path)
