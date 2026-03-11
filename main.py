import os

os.environ["GRPC_VERBOSITY"] = "ERROR"
os.environ["GLOG_minloglevel"] = "2"
os.environ["PYTORCH_ENABLE_MPS_FALLBACK"] = "1"

from marker.config.parser import ConfigParser
from marker.converters.pdf import PdfConverter
from marker.models import create_model_dict
from marker.output import save_output

# Load AI models (layout, OCR, table recognition, etc.)
models = create_model_dict()

# Options matching the CLI (output_dir, output_format, page_range, etc.)
options = {
    "output_dir": "output",
    "output_format": "markdown",
    "page_range": "0-3",  # First 3 pages only (0-indexed: 0, 1, 2)
    "paginate_output": True,  # Insert page markers in markdown: {page_id} + separator
    "page_separator": "-" * 48,  # Optional: separator between pages (default is 48 dashes)
}

config_parser = ConfigParser(options)
converter = PdfConverter(
    config=config_parser.generate_config_dict(),
    artifact_dict=models,
    processor_list=config_parser.get_processors(),
    renderer=config_parser.get_renderer(),
    llm_service=config_parser.get_llm_service(),
)

# Convert PDF
input_path = "sample1.pdf"
rendered = converter(input_path)
out_folder = config_parser.get_output_folder(input_path)
save_output(rendered, out_folder, config_parser.get_base_filename(input_path))

print(f"Saved to {out_folder}")
