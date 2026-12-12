# ==============================================================================
# FILE 1: models.py
# PURPOSE: Defines custom exceptions, TeaBatch & ExportTeaBatch OOP classes,
#          encapsulation (@property), inheritance, polymorphism, and batch logic.
# ==============================================================================


# 1. CUSTOM EXCEPTION CLASS (Exception Handling)
# Inherits from Python's built-in 'Exception' class so we can raise domain-
# specific errors when invalid weights, moisture %, or rates are entered.
class InvalidBatchError(Exception):
    """Raised when batch weight, moisture percentage, or rate violates rules."""
    pass


# 2. BASE / PARENT CLASS (Classes, Objects & Encapsulation)
class TeaBatch:
    """Represents a standard harvested green-leaf batch processed into made tea."""

    # Class Variables: shared across ALL TeaBatch (and subclass) instances
    estate_name = "Sylhet Heritage Tea Estate"
    made_tea_yield_ratio = 0.22   # Standard ~22% made-tea recovery from green leaf

    def __init__(
        self,
        batch_id: str,
        section: str,
        green_leaf_kg: float,
        moisture_pct: float,
        base_rate_per_kg: float,
        batch_type: str = "Standard",
    ):
        # Normalize string attributes using string methods (.strip(), .upper(), .title())
        self.batch_id = batch_id.strip().upper()
        self.section = section.strip().title()
        self.batch_type = batch_type.strip().title()

        # Public numeric attributes
        self.green_leaf_kg = float(green_leaf_kg)
        self.moisture_pct = float(moisture_pct)

        # Private attribute (Encapsulation via double-underscore name mangling '__')
        # External code cannot write 'batch.__rate_per_kg = -50' directly
        self.__rate_per_kg = 0.0

        # Validate inputs using comparison/logical operators and custom exceptions
        self._validate_batch_inputs(self.green_leaf_kg, self.moisture_pct, base_rate_per_kg)

        # Assign through the @property setter so validation runs automatically
        self.rate_per_kg = base_rate_per_kg

    def _validate_batch_inputs(self, green_leaf_kg: float, moisture_pct: float, rate: float):
        """Checks that weight, moisture %, and rate are within valid physical limits."""
        # Comparison operator '<=' and logical 'or' check for non-positive values
        if green_leaf_kg <= 0 or rate <= 0:
            raise InvalidBatchError("Green leaf weight and rate per kg must be greater than 0.")

        # Chained comparison checks whether moisture % is outside realistic 1% to 95% range
        if not (1.0 <= moisture_pct <= 95.0):
            raise InvalidBatchError("Moisture percentage must be between 1.0% and 95.0%.")

    # GETTER (@property): allows reading 'batch.rate_per_kg' like a normal attribute
    @property
    def rate_per_kg(self) -> float:
        return self.__rate_per_kg

    # SETTER (@rate_per_kg.setter): validates new rate whenever 'batch.rate_per_kg = x' runs
    @rate_per_kg.setter
    def rate_per_kg(self, value: float):
        # Comparison operator '<=' rejects zero or negative rates
        if value <= 0:
            raise InvalidBatchError("Rate per kg cannot be zero or negative.")
        self.__rate_per_kg = float(value)

    def get_made_tea_kg(self) -> float:
        """Converts raw green leaf weight (kg) into processed made-tea weight (kg)."""
        # Multiplication operator '*' computes made-tea yield
        return self.green_leaf_kg * self.made_tea_yield_ratio

    def get_quality_grade(self) -> str:
        """Determines tea quality grade based on moisture percentage."""
        # Conditional if/elif/else chain using '<=' comparison operator
        if self.moisture_pct <= 6.5:
            return "Grade A (Prime)"
        elif self.moisture_pct <= 8.5:
            return "Grade B (Standard)"
        else:
            return "Grade C (High Moisture)"

    # POLYMORPHISM: Subclasses can override get_effective_rate() with their own pricing rule
    def get_effective_rate(self) -> float:
        """Returns the auction rate per kg for a standard batch."""
        return self.rate_per_kg

    def get_batch_value(self) -> float:
        """Calculates total estimated auction value (in Taka) for this batch."""
        # Multiplication '*' combines made-tea weight with effective per-kg rate
        return self.get_made_tea_kg() * self.get_effective_rate()

    # DUNDER METHOD: Controls human-readable string output for print() / str()
    def __str__(self) -> str:
        return (
            f"[{self.batch_id}] {self.section} ({self.batch_type}) | "
            f"Green: {self.green_leaf_kg:.1f}kg -> Made: {self.get_made_tea_kg():.2f}kg | "
            f"{self.get_quality_grade()} | Value: {self.get_batch_value():.2f} Tk"
        )


# 3. CHILD / SUBCLASS (Inheritance, super() & Polymorphism)
class ExportTeaBatch(TeaBatch):
    """
    Subclass for premium clonal/export batches.
    Inherits from TeaBatch and overrides get_effective_rate() to apply a 15% export bonus.
    """

    export_bonus_multiplier = 1.15  # +15% premium over base rate

    def __init__(
        self,
        batch_id: str,
        section: str,
        green_leaf_kg: float,
        moisture_pct: float,
        base_rate_per_kg: float,
        destination_port: str = "Chattogram Export Hub",
    ):
        # super().__init__() calls TeaBatch.__init__() to set up shared attributes & validation
        super().__init__(
            batch_id=batch_id,
            section=section,
            green_leaf_kg=green_leaf_kg,
            moisture_pct=moisture_pct,
            base_rate_per_kg=base_rate_per_kg,
            batch_type="Export Clonal",
        )
        self.destination_port = destination_port.strip().title()

    # POLYMORPHIC OVERRIDE: Overrides parent method with export bonus pricing
    def get_effective_rate(self) -> float:
        # Multiplication '*' applies the 15% export premium to the encapsulated rate_per_kg
        return self.rate_per_kg * self.export_bonus_multiplier


# 4. ESTATE CONTROLLER CLASS (Dictionaries, Loops & Aggregations)
class EstateManager:
    """Stores TeaBatch / ExportTeaBatch objects and computes estate-wide totals."""

    def __init__(self):
        # Dictionary mapping batch_id (str) -> TeaBatch (or ExportTeaBatch) object
        self.batches = {}

    def register_batch(
        self,
        batch_id: str,
        section: str,
        green_leaf_kg: float,
        moisture_pct: float,
        base_rate_per_kg: float,
        is_export: bool = False,
        destination_port: str = "Chattogram Export Hub",
    ):
        clean_id = batch_id.strip().upper()

        # Equality '==' and logical 'or' check for empty required text fields
        if clean_id == "" or section.strip() == "":
            raise ValueError("Batch ID and Garden Section cannot be empty.")

        # Membership operator 'in' prevents duplicate Batch IDs
        if clean_id in self.batches:
            raise ValueError(f"Batch ID '{clean_id}' already exists!")

        # Conditional instantiation: creates either ExportTeaBatch or TeaBatch
        if is_export:
            batch_obj = ExportTeaBatch(
                batch_id=clean_id,
                section=section,
                green_leaf_kg=green_leaf_kg,
                moisture_pct=moisture_pct,
                base_rate_per_kg=base_rate_per_kg,
                destination_port=destination_port,
            )
        else:
            batch_obj = TeaBatch(
                batch_id=clean_id,
                section=section,
                green_leaf_kg=green_leaf_kg,
                moisture_pct=moisture_pct,
                base_rate_per_kg=base_rate_per_kg,
                batch_type="Standard",
            )

        # Store object in dictionary using batch_id as key
        self.batches[clean_id] = batch_obj

    def get_total_green_leaf(self) -> float:
        # 'for' loop accumulates green leaf weight across all batch objects
        total = 0.0
        for batch in self.batches.values():
            total += batch.green_leaf_kg
        return total

    def get_total_made_tea(self) -> float:
        total = 0.0
        for batch in self.batches.values():
            total += batch.get_made_tea_kg()
        return total

    def get_total_valuation(self) -> float:
        # Polymorphic call: batch.get_batch_value() automatically uses the right rate
        total = 0.0
        for batch in self.batches.values():
            total += batch.get_batch_value()
        return total

    def get_average_rate_per_kg(self) -> float:
        total_made = self.get_total_made_tea()
        # Guard against ZeroDivisionError when there are no batches yet
        if total_made == 0:
            return 0.0
        # True division '/' computes weighted average price per kg of made tea
        return self.get_total_valuation() / total_made