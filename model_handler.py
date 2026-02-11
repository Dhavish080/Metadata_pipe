"""
Vision Model Handler  
Uses Moondream2 for image metadata generation
Lightweight and optimized for Apple Silicon
"""

from transformers import AutoModelForCausalLM, AutoTokenizer
from PIL import Image
import json
import torch


class VisionModelHandler:
    def __init__(self, model_name="vikhyatk/moondream2", revision="2024-08-26"):
        """
        Initialize the Moondream2 model handler
        
        Args:
            model_name: HuggingFace model identifier
            revision: Model revision/version
        """
        self.model_name = model_name
        self.revision = revision
        self.model = None
        self.tokenizer = None
        
    def load_model(self):
        """
        Load the Moondream2 model
        Optimized and lightweight for M2
        """
        print(f"Loading model: {self.model_name}")
        print("Moondream2 is lightweight (~2GB) and optimized for fast inference...")
        
        try:
            # Load model
            self.model = AutoModelForCausalLM.from_pretrained(
                self.model_name,
                trust_remote_code=True,
                revision=self.revision,
                torch_dtype=torch.float16
            ).to("mps")  # Use Metal Performance Shaders on M2
            
            # Load tokenizer
            self.tokenizer = AutoTokenizer.from_pretrained(
                self.model_name,
                revision=self.revision
            )
            
            print(f"Model {self.model_name} loaded successfully!")
            
        except Exception as e:
            print(f"Error loading model: {e}")
            raise
        
    def generate_metadata(self, image_path):
        """
        Generate metadata from an image
        
        Args:
            image_path: Path to the image file
            
        Returns:
            dict: Contains title, description, and category
        """
        # Load image
        try:
            image = Image.open(image_path).convert("RGB")
        except Exception as e:
            raise ValueError(f"Failed to load image: {str(e)}")
        
        # Encode image
        enc_image = self.model.encode_image(image)
        
        # Generate each field separately for better results
        try:
            # Generate title
            title_prompt = (
               "Give a SHORT title (1 to 3 words only). "
               "Do NOT write a sentence. "
               "Return only the title words."
                        )

            title = self.model.answer_question(
                enc_image, 
                title_prompt, 
                self.tokenizer
            ).strip()
            
            # Generate description
            desc_prompt = "Describe this artwork in 2-3 sentences:"
            description = self.model.answer_question(
                enc_image,
                desc_prompt,
                self.tokenizer
            ).strip()
            
            # Generate category
            cat_prompt = "What type of artwork is this? Choose one: painting, sculpture, photograph, drawing, print, coin, or other. Answer with just one word:"
            category = self.model.answer_question(
                enc_image,
                cat_prompt,
                self.tokenizer
            ).strip().lower()
            
            # Clean up category
            valid_categories = ["painting", "sculpture", "photograph", "drawing", "print", "coin", "other"]
            if category not in valid_categories:
                # Try to find a match
                for cat in valid_categories:
                    if cat in category:
                        category = cat
                        break
                else:
                    category = "other"
            
            metadata = {
                "title": title[:100],  # Limit length
                "description": description[:500],
                "category": category
            }
            
            print(f"Generated metadata: {metadata}")
            return metadata
            
        except Exception as e:
            print(f"Generation error: {e}")
            import traceback
            traceback.print_exc()
            raise ValueError(f"Failed to generate metadata: {str(e)}")


# Singleton
_model_handler = None

def get_model_handler():
    """Get or create the model handler instance"""
    global _model_handler
    if _model_handler is None:
        _model_handler = VisionModelHandler()
        _model_handler.load_model()
    return _model_handler