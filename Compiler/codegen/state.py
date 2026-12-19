from Compiler.error import CodeGenError
from Compiler.codegen.units import Procedure

# the number of slots in a procedure
SLOT_COUNT = 256


class ProcedureState:
	"""
	Tracks the state of a procedure.
	"""
	def __init__(self, proc: Procedure) -> None:
		self.proc: Procedure = proc
		self.slots: list[bool] = [False for _ in range(SLOT_COUNT)]
		self.tmp_slots: set[int] = set()
		self.slots_stack: list[int] = []
		self.variable_assignments: dict[int, int] = {} # address to slot id


class GeneratorState:
	"""
	Tracks the current state of the generator. Procedures, slots and labels.
	"""

	def __init__(self) -> None:
		self._procedure_assignments: dict[int, int] = {} # address to procedure id
		self._proc_state: ProcedureState | None = None
		self._label_num: int = 0
		self._current_procedure_id: int = 1


	def clear(self):
		"Clears the state."
		self._proc_state = None
		self._procedure_assignments.clear()
		self._label_num = 0
		self._current_procedure_id = 1


	def generateProcedureId(self) -> int:
		"Return a new procedure ID starting from 1."
		curr_id = self._current_procedure_id
		self._current_procedure_id += 1
		return curr_id


	def newProcedure(self, proc: Procedure) -> None:
		"Start a new procedure context."
		self._proc_state = ProcedureState(proc)


	def endProcedure(self) -> None:
		"End the current procedure context."
		self._proc_state = None


	def assignProcId(self, proc: int, id: int):
		"Assign a procedure ID to a number (ideally the address of the procedure or function object)"
		self._procedure_assignments[proc] = id


	def getAssignedProcId(self, proc: int):
		"Get the assigned procedure id."
		return self._procedure_assignments[proc]


	def getCurrentState(self) -> ProcedureState:
		"Get the current procedure state."
		if self._proc_state is None:
			raise CodeGenError("No active procedure state.")
		return self._proc_state


	def getCurrentProcedure(self) -> Procedure:
		"Get the current procedure."
		return self.getCurrentState().proc


	def getSlotArray(self) -> list[bool]:
		"Get the slots array of the current procedure to see which slots are in use or not."
		return self.getCurrentState().slots


	def getAllActiveTempSlots(self) -> set[int]:
		"Get the temporary slots of the current procedure to see which slots are in use temporarily."
		return self.getCurrentState().tmp_slots

	
	def getSlot(self) -> int | None:
		"Find an empty slot in the current procedure context. Returns None if no empty slot is found."
		state = self.getCurrentState()
		for i, occupied in enumerate(state.slots):
			if not occupied:
				state.slots[i] = True
				return i
		return None


	def getContinuousSlots(self, count: int) -> list[int] | None:
		"Get `count` continuous slots, return None if the conditions could not be met."
		state = self.getCurrentState()
		found: bool = False
		candidate: int = 0

		for i, occupied in enumerate(state.slots):
			if occupied:
				found = False
				continue

			if not found:
				candidate = i
				found = True

			if (i - candidate + 1) == count:
				slots = list(range(candidate, i + 1))
				for s in slots:
					state.slots[s] = True
				return slots

		return None


	def getTempSlot(self) -> int | None:
		"Get a temporary slot for expression evaluations."
		slot = self.getSlot()
		if slot is not None:
			self.getCurrentState().tmp_slots.add(slot)
		return slot


	def getContinousTempSlots(self, count: int) -> list[int] | None:
		"Get `count` temporary continuous slots, return None if the conditions could not be met."
		slots = self.getContinuousSlots(count)
		if slots is None: return None
		for slot in slots:
			self.getCurrentState().tmp_slots.add(slot)
		return slots


	def freeSlot(self, slot: int) -> None:
		"Free a slot."
		state = self.getCurrentState()
		state.slots[slot] = False
		state.tmp_slots.discard(slot)


	def freeSlotIfTemp(self, slot: int) -> None:
		"Only free a slot if it was temporary. Prevents freeing of variable slots."
		state = self.getCurrentState()
		if slot in state.tmp_slots:
			state.slots[slot] = False
			state.tmp_slots.remove(slot)


	def pushSlot(self, slot: int) -> None:
		"Push a slot to the stack."
		self.getCurrentState().slots_stack.append(slot)


	def popSlot(self) -> int:
		"Pop a slot from the stack."
		return self.getCurrentState().slots_stack.pop()


	def assignSlot(self, id: int, slot: int):
		"Assign a slot to a number (ideally the address of the variable object)"
		self.getCurrentState().variable_assignments[id] = slot


	def getAssignedSlot(self, id: int) -> int:
		"Get the assgined slot."
		return self.getCurrentState().variable_assignments[id]


	def label(self) -> int:
		"Get a label ID to be used for Label generation."
		self._label_num += 1
		return self._label_num
