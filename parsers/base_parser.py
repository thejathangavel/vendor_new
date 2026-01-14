from abc import ABC, abstractmethod

class BaseParser(ABC):
    @abstractmethod
    def parse(self, file_path_or_content, metadata=None):
        """
        Parse the content and return a list of dictionaries.
        Each dictionary should have:
        - vendor_name
        - vendor_email
        - part_number
        - price
        - quantity
        - lead_time
        - source_file
        """
        pass
