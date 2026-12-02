// QTAI course 3. Adapted from textbook Appendix A; local simulator examples.
import Std.Measurement.*;
import Std.Diagnostics.*;

operation CourseBell() : Result[] {
    use qs = Qubit[2];
    H(qs[0]);
    CNOT(qs[0], qs[1]);
    MResetEachZ(qs)
}

operation CourseOrder() : Result[] {
    use qs = Qubit[2];
    X(qs[0]);
    MResetEachZ(qs)
}

operation CourseOneState(theta : Double) : Unit {
    use q = Qubit();
    Ry(theta, q);
    DumpMachine();
    Reset(q);
}

operation CourseOneTerm(theta : Double, axis : Pauli) : Result {
    use q = Qubit();
    Ry(theta, q);
    let result = Measure([axis], [q]);
    Reset(q);
    result
}
